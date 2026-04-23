# Intelligent Document & Data Analyzer 🤖

An advanced, locally-hosted AI Assistant powered by Google's Gemini that is capable of analyzing complex files natively, summarizing their contents, and answering contextual queries about them. It even comes equipped with an execution engine capable of dynamically generating and rendering data charts directly onto your screen!

## Supported Formats
- Comma Separated Values (`.csv`)
- Excel Spreadsheets (`.xlsx`, `.xls`)
- Apache Parquet (`.parquet`)
- Word Documents (`.docx`)
- PDFs (`.pdf`)

---

## 🚀 How to Start the Application

This app runs securely on your machine using Python and a virtual environment.

1. **Open your Terminal**.
2. **Navigate to this project directory**:
   ```bash
   cd /Users/mat/Desktop/mat/ai_projects/simple_analytics
   ```
3. **Activate the Virtual Environment**:
   ```bash
   source venv/bin/activate
   ```
4. **Launch Streamlit**:
   ```bash
   streamlit run app.py
   ```
   *The application should automatically open a new tab in your web browser. If it doesn't, navigate to `http://localhost:8501` manually in your browser.*

---

## 🧠 How to Use the Application

1. **Supply your API Key**: 
   When the web interface loads, expand the **left sidebar** and locate the **"🔑 Configuration"** panel. Paste in your active **Google Gemini API Key**.
   *(If you don't have one, click the link directly beneath the input field to generate one for free).*
2. **Upload a File**: 
   Drag and drop any supported document type directly into the central dashed box labeled **"Upload your file"**.
3. **Wait for the Summary**:
   The engine will briefly process your text/data, pass the context directly to Gemini, and respond with an immediate robust summary.
4. **Engage the Chat**:
   Once the summary is generated, a chat box will appear at the bottom. Use it to ask contextual data questions like:
   - *"What is the main finding in this document?"*
   - *"How many total accounts are listed in the finance sheet?"*
5. **Draw Charts** *(Tabular Data Only)*:
   If your uploaded data is a CSV, Excel sheet, or Parquet file, you can instruct the assistant to draw a dashboard!
   - *"Can you plot a bar chart comparing salaries across engineering?"*
   *(The AI will write python execution scripts using `matplotlib` and map the chart straight into the chat view!)*

---

## ⏹ How to Stop the Application

To shut down the local server running the application:

1. Return to the active **Terminal window** where you ran `streamlit run app.py`.
2. Press **`Ctrl + C`** on your keyboard. 
3. The server process will officially terminate. You can then safely close your browser tab.
4. *(Optional)* To exit the python virtual environment, type:
   ```bash
   deactivate
   ```
