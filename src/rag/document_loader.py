"""Document loader for ingesting knowledge base documents into the RAG pipeline."""

import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from src.config import KNOWLEDGE_BASE_DIR, CHUNK_SIZE, CHUNK_OVERLAP


def load_knowledge_base():
    """Load all markdown documents from the knowledge base directory."""
    loader = DirectoryLoader(
        KNOWLEDGE_BASE_DIR,
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    )
    documents = loader.load()

    for doc in documents:
        filename = os.path.basename(doc.metadata.get("source", ""))
        doc.metadata["filename"] = filename
        doc.metadata["doc_id"] = filename.replace(".md", "")
        doc.metadata["source"] = filename
        doc.metadata["user_uploaded"] = False
        doc.metadata["pathway_id"] = None

    return documents


def split_documents(documents):
    """Split documents into chunks for embedding."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n## ", "\n### ", "\n#### ", "\n\n", "\n", " "],
    )
    chunks = splitter.split_documents(documents)
    return chunks
