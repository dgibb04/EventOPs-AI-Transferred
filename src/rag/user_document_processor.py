"""User document ingestion via Docling for pathway-specific RAG context."""

import hashlib
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document

from src.config import CHROMA_COLLECTION_NAME, CHROMA_PERSIST_DIR
from src.rag.document_loader import split_documents
from src.rag.vector_store import get_embedding_function

SUPPORTED_TYPES = {".pdf", ".docx", ".doc", ".pptx", ".txt", ".html", ".md"}


def ingest_user_document(file_path: str, pathway_id: str, doc_role: str = "content") -> dict:
    """
    doc_role: "template" — defines output structure/format (e.g. curriculum templates)
              "content"  — domain reference material (e.g. technical PDFs, reading lists)
    """
    """
    Parse a user-uploaded file with Docling and add its chunks to ChromaDB.
    Returns metadata about what was ingested.
    """
    path = Path(file_path)
    if path.suffix.lower() not in SUPPORTED_TYPES:
        raise ValueError(f"Unsupported file type: {path.suffix}")

    from docling.document_converter import DocumentConverter

    converter = DocumentConverter()
    result = converter.convert(str(path))
    markdown_text = result.document.export_to_markdown()

    doc_id = hashlib.md5(path.name.encode()).hexdigest()[:8]
    doc = Document(
        page_content=markdown_text,
        metadata={
            "source": path.name,
            "doc_id": doc_id,
            "pathway_id": pathway_id,
            "user_uploaded": True,
            "doc_role": doc_role,
        },
    )

    chunks = split_documents([doc])

    vector_store = Chroma(
        collection_name=CHROMA_COLLECTION_NAME,
        embedding_function=get_embedding_function(),
        persist_directory=CHROMA_PERSIST_DIR,
    )
    vector_store.add_documents(chunks)

    return {"file": path.name, "chunks_added": len(chunks), "doc_id": doc_id}


def delete_pathway_documents(pathway_id: str) -> int:
    """Remove all user-uploaded chunks for a pathway from ChromaDB. Returns count deleted."""
    vector_store = Chroma(
        collection_name=CHROMA_COLLECTION_NAME,
        embedding_function=get_embedding_function(),
        persist_directory=CHROMA_PERSIST_DIR,
    )
    results = vector_store.get(
        where={"$and": [{"pathway_id": {"$eq": pathway_id}}, {"user_uploaded": {"$eq": True}}]}
    )
    ids = results["ids"]
    if ids:
        vector_store.delete(ids=ids)
    return len(ids)


def list_user_documents(pathway_id: str) -> list[str]:
    """Return filenames of user-uploaded docs indexed for a given pathway."""
    vector_store = Chroma(
        collection_name=CHROMA_COLLECTION_NAME,
        embedding_function=get_embedding_function(),
        persist_directory=CHROMA_PERSIST_DIR,
    )
    results = vector_store.get(
        where={"$and": [{"pathway_id": {"$eq": pathway_id}}, {"user_uploaded": {"$eq": True}}]}
    )
    sources = {m["source"] for m in results["metadatas"] if m}
    return sorted(sources)
