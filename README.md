# RAG Document Chatbot

This project is a web-based chatbot that allows users to upload documents and ask questions about their content. It uses a Retrieval-Augmented Generation (RAG) approach, which means the app first finds the most relevant parts of the uploaded document and then uses a language model to answer the question based on that context.

## Project Overview

The application provides a simple interface where a user can:

- Upload a document in PDF, CSV, PPT, or PPTX format
- Provide a Google Drive link or an absolute file path
- Ask questions in natural language
- Get answers based on the uploaded document content

This is useful for document search, report analysis, study material review, and knowledge extraction from files.

## Tech Stack

### Frontend
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask

### AI / NLP Libraries
- LangChain
- Ollama
- FAISS
- PyPDF / Pandas / Unstructured / python-pptx

## Why These Technologies Were Used

- Flask: used to build the web application and handle routes like file upload and chat requests.
- HTML, CSS, and JavaScript: used to create a simple and interactive user interface.
- LangChain: used to connect the document retrieval process with the language model in a clean and structured way.
- Ollama: used to run AI models locally, so the project can generate answers without depending on a paid external API.
- FAISS: used to store and search document embeddings efficiently for fast similarity search.
- Python: used because it has strong support for AI, NLP, and document processing libraries.

## How the Application Works

1. The user uploads a document through the web interface.
2. The backend reads and extracts content from the file.
3. The document is split into smaller chunks.
4. Each chunk is converted into embeddings and stored in a FAISS vector database.
5. When the user asks a question, the app searches the vector database for relevant chunks.
6. The retrieved chunks are passed to the language model.
7. The model generates an answer based only on the relevant document context.

This process is called Retrieval-Augmented Generation (RAG).

## Project Structure

- app.py: main Flask application and API routes
- config.py: project configuration and environment settings
- templates/: HTML frontend files
- static/: CSS and JavaScript files
- utils/: document loading, chunking, embeddings, and chatbot logic
- uploads/: uploaded files are stored here
- vector_store/: FAISS vector database files

## Requirements

Before running the app, make sure the following are installed:

- Python 3.10 or above
- pip
- Ollama
- Tesseract OCR (recommended for PPTX OCR support)

## Step-by-Step Setup and Run

### 1. Open the project folder
Open the project folder in your terminal:

```bash
cd "C:\Users\Admin\OneDrive\Documents\chatbot app"
```

### 2. Create a virtual environment

```bash
python -m venv chatbot_env
```

### 3. Activate the virtual environment

On Windows PowerShell:

```powershell
chatbot_env\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Install and start Ollama
If Ollama is not installed yet, install it from the official Ollama website.

Then pull the required AI models:

```bash
ollama pull llama3.1
ollama pull nomic-embed-text
```

Make sure Ollama is running in the background.

### 6. Run the application

```bash
python app.py
```

The app will start on:

```text
http://127.0.0.1:5000
```

### 7. Use the app

1. Open your browser and go to http://127.0.0.1:5000
2. Upload a document
3. Click "Load Document"
4. Ask a question in the chat box
5. Read the answer generated from the document content

## Notes

- The project uses local models through Ollama, so it works without needing a Google API key in the current setup.
- For scanned or image-based PowerPoint files, OCR support is used through Tesseract.
- If the app gives an error, make sure:
  - Ollama is installed and running
  - The required models were pulled successfully
  - Tesseract is installed correctly if you are using PPTX files

## Summary

This chatbot is a practical example of a modern AI application that combines:

- a web frontend
- a Python backend
- document processing
- vector search
- a local language model

It demonstrates how AI can be used to answer questions from documents in a fast and intelligent way.
