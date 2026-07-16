# import os
# import shutil

# from config import Config

# from langchain_community.document_loaders import (
#     PyPDFLoader,
#     CSVLoader,
#     UnstructuredPowerPointLoader
# )

# from langchain.text_splitter import RecursiveCharacterTextSplitter

# # from langchain_google_genai import GoogleGenerativeAIEmbeddings
# from langchain_community.embeddings import OllamaEmbeddings
# from langchain_community.vectorstores import FAISS
# from utils.chunker import chunk_documents
# from utils.embeddings import EmbeddingManager


# def load_document(file_path):
#     """
#     Detect file type and load the document.
#     """

#     extension = os.path.splitext(file_path)[1].lower()

#     if extension == ".pdf":
#         loader = PyPDFLoader(file_path)
#         print(f"Loading PDF document: {loader}")

#     elif extension == ".csv":
#         loader = CSVLoader(file_path)

#     elif extension in [".ppt", ".pptx"]:
#         loader = UnstructuredPowerPointLoader(file_path)

#     else:
#         raise Exception(
#             "Unsupported file type. Supported: PDF, CSV, PPT, PPTX"
#         )

#     documents = loader.load()
#     print(f"Loaded {len(documents)} documents from {file_path}")
#     return documents


# def create_chunks(documents):
#     """
#     Split documents into chunks.
#     """

#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=Config.CHUNK_SIZE,
#         chunk_overlap=Config.CHUNK_OVERLAP
#     )

#     chunks = splitter.split_documents(documents)

#     return chunks


# def create_vector_store(chunks):
#     """
#     Generate Gemini embeddings and create FAISS index.
#     """

#     # embeddings = GoogleGenerativeAIEmbeddings(
#     #     model="models/gemini-embedding-2",
#     #     google_api_key=Config.GOOGLE_API_KEY
#     # )
#     embeddings = OllamaEmbeddings(
#         model="nomic-embed-text"
#     )

#     vectordb = FAISS.from_documents(
#         chunks,
#         embeddings
#     )

#     # Remove old vector store if exists
#     if os.path.exists(Config.VECTOR_DB_PATH):
#         shutil.rmtree(Config.VECTOR_DB_PATH)

#     os.makedirs(Config.VECTOR_DB_PATH, exist_ok=True)

#     vectordb.save_local(Config.VECTOR_DB_PATH)

#     return len(chunks)


# # def process_document(file_path):
# #     """
# #     Complete pipeline:
# #     Load
# #     -> Chunk
# #     -> Embed
# #     -> Save Vector DB
# #     """

# #     documents = load_document(file_path)

# #     if len(documents) == 0:
# #         raise Exception("No readable content found.")

# #     chunks = create_chunks(documents)

# #     total_chunks = create_vector_store(chunks)

# #     return (
# #         f"Document processed successfully. "
# #         f"{total_chunks} chunks created."
# #     )




# def process_document(file_path):
#     print(f"Processing document: {file_path}")
#     documents = load_document(file_path)

#     if len(documents) == 0:
#         raise Exception("No readable content found.")

#     chunks = chunk_documents(documents)

#     embedding_manager = EmbeddingManager()

#     embedding_manager.create_vector_store(chunks)
    
#     return f"Document processed successfully. {len(chunks)} chunks created."
#####################################################################################################
"""
Custom loader for PowerPoint decks where slides are flattened images
(scanned/exported decks with no real text objects) — UnstructuredPowerPointLoader
returns empty/near-empty content for these, so this OCRs each slide's image instead.
"""

import io
from pptx import Presentation
from PIL import Image
import pytesseract
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
from langchain_core.documents import Document
import os
import shutil

from config import Config

from langchain_community.document_loaders import (
    PyPDFLoader,
    CSVLoader,
    UnstructuredPowerPointLoader
)

from langchain.text_splitter import RecursiveCharacterTextSplitter

# from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from utils.chunker import chunk_documents
from utils.embeddings import EmbeddingManager


def _ocr_image(image_bytes, min_width=1600):
    img = Image.open(io.BytesIO(image_bytes)).convert("L")
    if img.width < min_width:
        scale = min_width / img.width
        img = img.resize((int(img.width * scale), int(img.height * scale)))
    return pytesseract.image_to_string(img)


def load_pptx_with_ocr(file_path):
    """
    Load a .pptx file, OCR-ing any full-slide (or embedded) pictures,
    and return a list of LangChain Document objects — one per slide,
    matching the interface UnstructuredPowerPointLoader / PyPDFLoader use.
    """
    prs = Presentation(file_path)
    documents = []

    for i, slide in enumerate(prs.slides, start=1):
        slide_text_parts = []

        for shape in slide.shapes:
            if shape.shape_type == 13:  # PICTURE
                text = _ocr_image(shape.image.blob)
                if text.strip():
                    slide_text_parts.append(text.strip())
            elif getattr(shape, "has_text_frame", False):
                text = shape.text_frame.text.strip()
                if text:
                    slide_text_parts.append(text)

        page_content = "\n".join(slide_text_parts).strip()

        if page_content:
            documents.append(
                Document(
                    page_content=page_content,
                    metadata={
                        "source": file_path,
                        "slide_number": i,
                        "extraction_method": "ocr",
                    },
                )
            )

    print(f"[OCR loader] Extracted text from {len(documents)}/{len(prs.slides)} slides")
    return documents





def _pptx_has_real_text(documents, min_chars=30):
    """
    Heuristic: if UnstructuredPowerPointLoader barely extracted anything,
    the deck is almost certainly image-only slides.
    """
    total_chars = sum(len(doc.page_content.strip()) for doc in documents)
    return total_chars >= min_chars


def load_document(file_path):
    """
    Detect file type and load the document.
    """

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        loader = PyPDFLoader(file_path)
        print(f"Loading PDF document: {loader}")
        documents = loader.load()

    elif extension == ".csv":
        loader = CSVLoader(file_path)
        documents = loader.load()

    elif extension in [".ppt", ".pptx"]:
        loader = UnstructuredPowerPointLoader(file_path)
        documents = loader.load()

        # Fallback: image-only decks (e.g. scanned/exported slides) yield
        # little to no text from UnstructuredPowerPointLoader — OCR instead.
        if not _pptx_has_real_text(documents):
            print(
                f"'{file_path}' looks like an image-based PPTX "
                f"(little/no text found) — falling back to OCR."
            )
            documents = load_pptx_with_ocr(file_path)

    else:
        raise Exception(
            "Unsupported file type. Supported: PDF, CSV, PPT, PPTX"
        )

    print(f"Loaded {len(documents)} documents from {file_path}")
    return documents


def create_chunks(documents):
    """
    Split documents into chunks.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=Config.CHUNK_SIZE,
        chunk_overlap=Config.CHUNK_OVERLAP
    )

    chunks = splitter.split_documents(documents)

    return chunks


def process_document(file_path):
    print(f"Processing document: {file_path}")
    documents = load_document(file_path)

    if len(documents) == 0:
        raise Exception("No readable content found.")

    chunks = chunk_documents(documents)

    embedding_manager = EmbeddingManager()

    embedding_manager.create_vector_store(chunks)

    return f"Document processed successfully. {len(chunks)} chunks created."