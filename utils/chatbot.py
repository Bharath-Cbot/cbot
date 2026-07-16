# import os

# from config import Config

# from langchain_community.vectorstores import FAISS

# from langchain_google_genai import (
#     GoogleGenerativeAIEmbeddings,
#     ChatGoogleGenerativeAI
# )

# from langchain.chains import RetrievalQA
# # from langchain_classic.chains import RetrievalQA

# from langchain.prompts import PromptTemplate


# # -----------------------------
# # Gemini Embedding Model
# # -----------------------------

# embeddings = GoogleGenerativeAIEmbeddings(
#     model="models/gemini-embedding-2",
#     google_api_key=Config.GOOGLE_API_KEY
# )
# # from langchain_huggingface import HuggingFaceEmbeddings

# # embedding_model = HuggingFaceEmbeddings(
# #     model_name="sentence-transformers/all-MiniLM-L6-v2"
# # )


# # -----------------------------
# # Gemini LLM
# # -----------------------------

# llm = ChatGoogleGenerativeAI(
#     model="gemini-2.5-flash",
#     google_api_key=Config.GOOGLE_API_KEY,
#     temperature=0.2
# )


# # -----------------------------
# # Prompt
# # -----------------------------

# PROMPT = """
# You are a helpful AI assistant.

# Answer ONLY from the provided context.

# If the answer is not available in the context, reply exactly:

# "I couldn't find that information in the uploaded document."

# Do not use your own knowledge.

# Context:
# {context}

# Question:
# {question}

# Answer:
# """

# prompt = PromptTemplate(
#     template=PROMPT,
#     input_variables=["context", "question"]
# )


# # -----------------------------
# # Load FAISS
# # -----------------------------

# def load_vector_db():

#     if not os.path.exists(Config.VECTOR_DB_PATH):
#         raise Exception(
#             "No document has been processed yet."
#         )

#     vectordb = FAISS.load_local(
#         Config.VECTOR_DB_PATH,
#         embeddings,
#         allow_dangerous_deserialization=True
#     )

#     return vectordb


# # -----------------------------
# # Ask Question
# # -----------------------------

# def get_answer(question):
#     print(f"Received question: {question}")
#     vectordb = load_vector_db()
#     print("Vector database loaded. Creating retriever...")
#     retriever = vectordb.as_retriever(
#         search_type="similarity",
#         search_kwargs={
#             "k": Config.TOP_K
#         }
#     )
#     print(f"Retriever created: {retriever}")
#     qa = RetrievalQA.from_chain_type(
#         llm=llm,
#         retriever=retriever,
#         chain_type="stuff",
#         chain_type_kwargs={
#             "prompt": prompt
#         },
#         return_source_documents=False
#     )
#     print("RetrievalQA chain created. Invoking with question...")
#     result = qa.invoke({
#         "query": question
#     })
#     print(f"Result: {result}")
#     return result["result"]


#####################################################################################################3


import os

from config import Config

from langchain_community.vectorstores import FAISS

# from langchain_google_genai import (
#     GoogleGenerativeAIEmbeddings,
#     ChatGoogleGenerativeAI,
# )
from langchain_community.embeddings import OllamaEmbeddings
from langchain_core.prompts import PromptTemplate

from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain

import traceback


# =====================================
# Embeddings
# =====================================

# embeddings = GoogleGenerativeAIEmbeddings(
#     model="models/gemini-embedding-2",
#     google_api_key=Config.GOOGLE_API_KEY,
# )

embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

# =====================================
# LLM
# =====================================

# llm = ChatGoogleGenerativeAI(
#     model="gemini-2.5-flash",
#     google_api_key=Config.GOOGLE_API_KEY,
#     temperature=0.2,
# )
from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="llama3.1",
    temperature=0.2
)


# =====================================
# Prompt
# =====================================

PROMPT = """
You are a helpful AI assistant.

Answer ONLY from the provided context.

If the answer is not available in the context, reply exactly:

"I couldn't find that information in the uploaded document."

Do not use your own knowledge.

Context:
{context}

Question:
{input}

Answer:
"""

prompt = PromptTemplate(
    template=PROMPT,
    input_variables=["context", "input"],
)


# =====================================
# Load FAISS
# =====================================

def load_vector_db():

    if not os.path.exists(Config.VECTOR_DB_PATH):
        raise Exception("No document has been processed yet.")

    vectordb = FAISS.load_local(
        Config.VECTOR_DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True,
    )

    return vectordb


# =====================================
# Ask Question
# =====================================

def get_answer(question):

    try:

        print("=" * 60)
        print("Question:", question)

        vectordb = load_vector_db()

        print("Vector DB Loaded")

        retriever = vectordb.as_retriever(
            search_type="similarity",
            search_kwargs={"k": Config.TOP_K},
        )

        print("Retriever Created")

        # Test Retriever
        docs = retriever.invoke(question)

        print(f"Retrieved {len(docs)} document(s)")

        for i, doc in enumerate(docs):
            print(f"\nDocument {i+1}")
            print(doc.page_content[:300])

        # Create Document Chain
        document_chain = create_stuff_documents_chain(
            llm,
            prompt,
        )

        print("Document Chain Created")

        # Create Retrieval Chain
        retrieval_chain = create_retrieval_chain(
            retriever,
            document_chain,
        )

        print("Retrieval Chain Created")

        # Invoke
        result = retrieval_chain.invoke(
            {
                "input": question
            }
        )

        print("\nFull Result:")
        print(result)

        return result["answer"]

    except Exception as e:

        print("\nERROR OCCURRED")
        print(e)

        traceback.print_exc()

        return f"Error: {str(e)}"
