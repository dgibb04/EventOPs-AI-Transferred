"""Configuration and environment variable management for EventOps AI."""

import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
RESEND_FROM_EMAIL = os.getenv("RESEND_FROM_EMAIL", "EventOps AI <noreply@mail.study-share.app>")

LLM_MODEL = "gemini-3.1-flash-lite-preview"
EMBEDDING_MODEL = "models/gemini-embedding-2-preview"
FALLBACK_EMBEDDING_MODEL = "models/embedding-001"

CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "chroma_db")
KNOWLEDGE_BASE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "knowledge_base")
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output_artifacts")

CHROMA_COLLECTION_NAME = "eventops_knowledge_base"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
RETRIEVER_K = 4

# Reranking: fetch RERANK_FETCH_MULTIPLIER * k candidates, rerank, return top k
RERANKER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
RERANK_FETCH_MULTIPLIER = 3
