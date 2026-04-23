# Project Context: Universal File AI Agent

## Overview
This project is an AI agent that accepts multiple file formats (PDF, DOCX, CSV, Excel, Parquet), analyzes their contents, produces detailed summaries, and allows the user to ask context-aware questions. It is built using Streamlit and the Gemini API.

## Implementation Details
1. **Virtual Environment**: Used to keep dependencies isolated (`venv`).
2. **Library Stack**:
   - `streamlit` for the UI
   - `pandas` for processing CSV, Excel, and Parquet data.
   - `python-docx` for parsing DOCX text.
   - `PyMuPDF` (fitz) for reliable offline PDF text extraction.
   - `google-genai` for communicating with Google Gemini natively.
3. **Architecture**:
   - The user inputs their Gemini API key via the application sidebar (flexible approach instead of relying on environment vars).
   - Upon file upload, the appropriate library dynamically converts the document content into a unified string payload or pushes it via the `google-genai` API.
   - A system prompt directs Gemini to summarize the data visually.
   - Further user inputs are chained with the initial document's context inside the chat experience.

## Status History
- Initialization: Environment setup, dependencies selection.
