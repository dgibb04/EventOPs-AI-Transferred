"""Vector store management using ChromaDB for the RAG pipeline."""

import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from src.config import (
    GOOGLE_API_KEY,
    EMBEDDING_MODEL,
    CHROMA_PERSIST_DIR,
    CHROMA_COLLECTION_NAME,
    RETRIEVER_K,
)
from src.rag.document_loader import load_knowledge_base, split_documents


def get_embedding_function():
    """Return the Google Generative AI embedding function."""
    return GoogleGenerativeAIEmbeddings(
        model=EMBEDDING_MODEL,
        google_api_key=GOOGLE_API_KEY,
    )


def build_vector_store():
    """Build the ChromaDB vector store from knowledge base documents."""
    documents = load_knowledge_base()
    chunks = split_documents(documents)

    embeddings = get_embedding_function()

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=CHROMA_COLLECTION_NAME,
        persist_directory=CHROMA_PERSIST_DIR,
    )

    print(f"Vector store built with {len(chunks)} chunks from {len(documents)} documents.")
    return vector_store


def load_vector_store():
    """Load an existing ChromaDB vector store, or build one if it doesn't exist."""
    if os.path.exists(CHROMA_PERSIST_DIR) and os.listdir(CHROMA_PERSIST_DIR):
        embeddings = get_embedding_function()
        vector_store = Chroma(
            collection_name=CHROMA_COLLECTION_NAME,
            persist_directory=CHROMA_PERSIST_DIR,
            embedding_function=embeddings,
        )
        return vector_store

    return build_vector_store()


def get_retriever():
    """Get a retriever from the vector store for RAG queries."""
    vector_store = load_vector_store()
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": RETRIEVER_K},
    )


def query_knowledge_base(query: str, k: int = RETRIEVER_K) -> list:
    """Query the knowledge base and return relevant document chunks with sources."""
    vector_store = load_vector_store()
    results = vector_store.similarity_search_with_score(query, k=k)

    formatted_results = []
    for doc, score in results:
        formatted_results.append({
            "content": doc.page_content,
            "source": doc.metadata.get("filename", "Unknown"),
            "doc_id": doc.metadata.get("doc_id", "Unknown"),
            "relevance_score": round(1 - score, 4),
        })

    return formatted_results
