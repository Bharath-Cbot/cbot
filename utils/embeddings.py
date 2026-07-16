import os
import shutil

from config import Config

# from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS


class EmbeddingManager:

    def __init__(self):

        # self.embedding_model = GoogleGenerativeAIEmbeddings(
        #     model="models/gemini-embedding-2",
        #     google_api_key=Config.GOOGLE_API_KEY
        # )
        from langchain_community.embeddings import OllamaEmbeddings

        self.embedding_model = OllamaEmbeddings(
            model="nomic-embed-text"
        )

    # -----------------------------------------
    # Create Vector Store
    # -----------------------------------------

    # def create_vector_store(self, chunks):

    #     vector_db = FAISS.from_documents(
    #         documents=chunks,
    #         embedding=self.embedding_model
    #     )

    #     # Delete previous vector database
    #     if os.path.exists(Config.VECTOR_DB_PATH):
    #         shutil.rmtree(Config.VECTOR_DB_PATH)

    #     os.makedirs(Config.VECTOR_DB_PATH, exist_ok=True)

    #     vector_db.save_local(Config.VECTOR_DB_PATH)

    #     return vector_db
    def create_vector_store(self, chunks):

        print("Step 1: Starting embeddings...")
        print(f"Total chunks: {len(chunks)}")
        vector_db = FAISS.from_documents(
            documents=chunks,
            embedding=self.embedding_model
        )

        print("Step 2: Embeddings completed.")

        if os.path.exists(Config.VECTOR_DB_PATH):
            shutil.rmtree(Config.VECTOR_DB_PATH)

        os.makedirs(Config.VECTOR_DB_PATH, exist_ok=True)

        print("Step 3: Saving FAISS...")

        vector_db.save_local(Config.VECTOR_DB_PATH)

        print("Step 4: Vector store saved.")

        return vector_db

    # -----------------------------------------
    # Load Existing Vector Store
    # -----------------------------------------

    def load_vector_store(self):

        if not os.path.exists(Config.VECTOR_DB_PATH):
            raise Exception(
                "No vector database found. Please load a document first."
            )

        vector_db = FAISS.load_local(
            Config.VECTOR_DB_PATH,
            self.embedding_model,
            allow_dangerous_deserialization=True
        )

        return vector_db

    # -----------------------------------------
    # Check Vector Store Exists
    # -----------------------------------------

    def vector_store_exists(self):

        return os.path.exists(Config.VECTOR_DB_PATH)

    # -----------------------------------------
    # Delete Vector Store
    # -----------------------------------------

    def delete_vector_store(self):

        if os.path.exists(Config.VECTOR_DB_PATH):
            shutil.rmtree(Config.VECTOR_DB_PATH)

            return True

        return False

##############################################################################################

# import os
# import shutil

# from config import Config

# from langchain_community.vectorstores import FAISS
# from langchain_community.embeddings import OllamaEmbeddings


# class EmbeddingManager:

#     def __init__(self):
#         # Ollama Embedding Model
#         self.embedding_model = OllamaEmbeddings(
#             model="nomic-embed-text"
#         )

#     # -----------------------------------------
#     # Create Vector Store
#     # -----------------------------------------
#     def create_vector_store(self, chunks):

#         if not chunks:
#             raise Exception("No chunks found to create vector store.")

#         print("=" * 60)
#         print(f"Total chunks: {len(chunks)}")
#         print("Generating embeddings...")

#         vector_db = FAISS.from_documents(
#             documents=chunks,
#             embedding=self.embedding_model
#         )

#         print("Embeddings completed.")

#         # Delete existing vector database
#         if os.path.exists(Config.VECTOR_DB_PATH):
#             shutil.rmtree(Config.VECTOR_DB_PATH)

#         os.makedirs(Config.VECTOR_DB_PATH, exist_ok=True)

#         print("Saving FAISS index...")

#         vector_db.save_local(Config.VECTOR_DB_PATH)

#         print("Vector store saved successfully.")

#         return vector_db

#     # -----------------------------------------
#     # Load Vector Store
#     # -----------------------------------------
#     def load_vector_store(self):

#         if not os.path.exists(Config.VECTOR_DB_PATH):
#             raise Exception(
#                 "Vector database not found. Please upload a document first."
#             )

#         vector_db = FAISS.load_local(
#             Config.VECTOR_DB_PATH,
#             self.embedding_model,
#             allow_dangerous_deserialization=True
#         )

#         return vector_db

#     # -----------------------------------------
#     # Delete Vector Store
#     # -----------------------------------------
#     def delete_vector_store(self):

#         if os.path.exists(Config.VECTOR_DB_PATH):
#             shutil.rmtree(Config.VECTOR_DB_PATH)
#             return True

#         return False

#     # -----------------------------------------
#     # Check if Vector Store Exists
#     # -----------------------------------------
#     def vector_store_exists(self):

#         return os.path.exists(Config.VECTOR_DB_PATH)