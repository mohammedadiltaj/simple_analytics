import streamlit as st
import pandas as pd
import docx
import fitz  # PyMuPDF
from google import genai
from google.genai import types
import io
import os
import re
import matplotlib.pyplot as plt

st.set_page_config(page_title="Data & Doc Analyzer Agent", page_icon="🤖", layout="wide")
password="this_is_my_password"

# Custom UI aesthetics according to system prompt instructions
st.markdown("""
<style>
    .stChatFloatingInputContainer {
        padding-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("🤖 Intelligent Document & Data Analyzer")
st.markdown("Upload a PDF, DOCX, CSV, Excel, or Parquet file. Our Gemini-powered agent will analyze your data, summarize it, and answer your questions.")

# Sidebar for API Key
with st.sidebar:
    st.header("🔑 Configuration")
    api_key_input = st.text_input("Gemini API Key", type="password", help="Enter your Google Gemini API key to proceed.")
    st.markdown("[Get an API key](https://aistudio.google.com/app/apikey)")
    
    st.divider()
    st.markdown("### Document Status")
    if "doc_summary" in st.session_state:
        st.success("Document analyzed successfully!")
    else:
        st.info("Awaiting document upload...")

def extract_text_from_pdf(file_bytes):
    pdf = fitz.open(stream=file_bytes, filetype="pdf")
    text = ""
    for page in pdf:
        text += page.get_text()
    return text

def extract_text_from_docx(file_bytes):
    doc = docx.Document(io.BytesIO(file_bytes))
    return "\n".join([paragraph.text for paragraph in doc.paragraphs])

def process_dataframe(df):
    """Summarize dataframe or convert it to a markdown format for context"""
    buffer = io.StringIO()
    df.info(buf=buffer)
    info_str = buffer.getvalue()
    
    # We slice head to avoid huge context, but keep up to 1000 rows
    sample_data = df.head(1000).to_csv(index=False)
    
    context = f"Dataframe Info:\n{info_str}\n\nData Sample (first 1000 rows max):\n{sample_data}"
    return context

@st.cache_data(show_spinner=False)
def parse_document(file_name, file_bytes):
    ext = file_name.split('.')[-1].lower()
    
    if ext == 'pdf':
        return extract_text_from_pdf(file_bytes), None
    elif ext == 'docx':
        return extract_text_from_docx(file_bytes), None
    elif ext == 'csv':
        df = pd.read_csv(io.BytesIO(file_bytes))
        return process_dataframe(df), df
    elif ext in ['xls', 'xlsx']:
        df = pd.read_excel(io.BytesIO(file_bytes))
        return process_dataframe(df), df
    elif ext == 'parquet':
        df = pd.read_parquet(io.BytesIO(file_bytes))
        return process_dataframe(df), df
    else:
        raise ValueError(f"Unsupported file type: {ext}")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "doc_context" not in st.session_state:
    st.session_state.doc_context = None
if "doc_summary" not in st.session_state:
    st.session_state.doc_summary = None
if "chat_session" not in st.session_state:
    st.session_state.chat_session = None
if "genai_client" not in st.session_state:
    st.session_state.genai_client = None
if "current_df" not in st.session_state:
    st.session_state.current_df = None

uploaded_file = st.file_uploader("Upload your file", type=['csv', 'xlsx', 'xls', 'parquet', 'pdf', 'docx'])

if uploaded_file is not None and not st.session_state.doc_context:
    if not api_key_input:
        st.warning("⚠️ Please enter your Gemini API Key in the sidebar to analyze the document.")
    else:
        with st.spinner("Extracting data and analyzing document... Generating summary..."):
            try:
                # 1. Parse File Base Content
                file_bytes = uploaded_file.read()
                raw_context, df_obj = parse_document(uploaded_file.name, file_bytes)
                if df_obj is not None:
                    st.session_state.current_df = df_obj
                
                # 2. Setup Gemini Client & Create Summary
                st.session_state.genai_client = genai.Client(api_key=api_key_input)
                # We use a chat session so we can attach context to the history
                system_instruction = "You are a data analysis assistant.\nIf you generate Python code for charts, ensure it uses `streamlit` (as `st`) and `matplotlib.pyplot` (as `plt`). Do not use plt.show(), instead use `st.pyplot(fig)` or Streamlit's native charting functions. Assume the variables `df` (the pandas dataframe uploaded by the user), `pd`, `plt`, and `st` are already available in your execution scope. Enclose your python code securely in ```python ... ``` blocks. Only generate executable script."
                
                chat = st.session_state.genai_client.chats.create(
                    model="gemini-2.5-flash-lite",
                    config=types.GenerateContentConfig(system_instruction=system_instruction)
                )
                
                st.session_state.doc_context = raw_context
                st.session_state.chat_session = chat
                
                # First Prompt: Send the context and explicitly ask for a detailed summary
                summary_prompt = f"Here is a document/data file named {uploaded_file.name}. Please analyze the data and provide a detailed structured summary.\n\nDOCUMENT CONTEXT:\n{raw_context}"
                response = chat.send_message(summary_prompt)
                
                st.session_state.doc_summary = response.text
                st.session_state.messages.append({"role": "assistant", "content": f"**Document Summary for {uploaded_file.name}**\n\n" + response.text})
                
                st.rerun()
            except Exception as e:
                st.error(f"Error processing file: {e}")

def render_message_with_code(message):
    st.markdown(message["content"])
    if message["role"] == "assistant" and "```python" in message["content"]:
        code_blocks = re.findall(r'```python\n(.*?)```', message["content"], re.DOTALL)
        for code in code_blocks:
            with st.expander("Show Executed AI Code"):
                st.code(code, language='python')
            try:
                env = {"st": st, "pd": pd, "plt": plt, "df": st.session_state.get("current_df")}
                exec(code, env)
            except Exception as e:
                st.error(f"Error executing chart code: {e}")

# Render chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        render_message_with_code(message)

# Chat input for Q&A
if prompt := st.chat_input("Ask a question about the uploaded document..."):
    if not api_key_input:
        st.error("Please enter a Gemini API Key.")
    elif not st.session_state.doc_context:
        st.error("Please upload a document to begin chatting.")
    else:
        # User message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Agent response
        with st.chat_message("assistant"):
            try:
                chat = st.session_state.chat_session
                response = chat.send_message(prompt)
                
                new_msg = {"role": "assistant", "content": response.text}
                st.session_state.messages.append(new_msg)
                
                # We let the helper render the message AND execute the code dynamically onto the canvas safely inline
                render_message_with_code(new_msg)
                
            except Exception as e:
                st.error(f"Error generating response: {e}")

# Clear Chat button
if st.session_state.messages:
if st.button("Reset Analysis & Chat"):
    st.session_state.messages = []
    st.session_state.doc_context = None
    st.session_state.doc_summary = None
    st.session_state.chat_session = None
    st.session_state.genai_client = None
    st.rerun()
