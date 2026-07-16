import os
from dotenv import load_dotenv

load_dotenv()

class Config:

    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

    UPLOAD_FOLDER = "uploads"

    VECTOR_DB_PATH = "vector_store"

    ALLOWED_EXTENSIONS = {
        "pdf",
        "csv",
        "ppt",
        "pptx"
    }

    CHUNK_SIZE = 2000

    CHUNK_OVERLAP = 200

    TOP_K = 5