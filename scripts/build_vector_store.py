"""Script to build the ChromaDB vector store from knowledge base documents."""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.rag.vector_store import build_vector_store


def main():
    print("EventOps AI — Knowledge Base Indexer")
    print("=" * 40)
    print("Building vector store from knowledge base documents...")
    vector_store = build_vector_store()
    print("Done! Vector store is ready.")


if __name__ == "__main__":
    main()
