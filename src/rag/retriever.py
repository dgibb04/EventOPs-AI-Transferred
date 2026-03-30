"""RAG retriever module that provides context-enriched queries for the workflow."""

from src.rag.vector_store import query_knowledge_base


def retrieve_relevant_context(query: str, k: int = 4) -> dict:
    """Retrieve relevant knowledge base context for a given query.

    Returns a dict with formatted context string and source citations.
    """
    results = query_knowledge_base(query, k=k)

    if not results:
        return {
            "context": "No relevant documents found in the knowledge base.",
            "sources": [],
        }

    context_parts = []
    sources = []

    for i, result in enumerate(results, 1):
        context_parts.append(
            f"[Source {i}: {result['source']}]\n{result['content']}"
        )
        if result["source"] not in sources:
            sources.append(result["source"])

    return {
        "context": "\n\n---\n\n".join(context_parts),
        "sources": sources,
    }


def retrieve_setup_guides(topic: str) -> dict:
    """Retrieve technical setup guides relevant to a workshop topic."""
    query = f"technical setup guide environment installation requirements for {topic}"
    return retrieve_relevant_context(query, k=3)


def retrieve_syllabus_templates(topic: str) -> dict:
    """Retrieve syllabus templates relevant to a workshop topic."""
    query = f"workshop syllabus template curriculum modules for {topic}"
    return retrieve_relevant_context(query, k=3)


def retrieve_venue_constraints(venue_type: str) -> dict:
    """Retrieve venue-specific constraints and specifications."""
    query = f"venue specifications constraints capacity bandwidth power for {venue_type}"
    return retrieve_relevant_context(query, k=3)


def retrieve_scheduling_guidelines(audience_level: str, duration: str) -> dict:
    """Retrieve scheduling and pacing guidelines."""
    query = f"scheduling pacing guidelines breaks for {audience_level} audience {duration} duration workshop"
    return retrieve_relevant_context(query, k=3)


def retrieve_accessibility_standards() -> dict:
    """Retrieve accessibility standards and requirements."""
    query = "accessibility standards requirements inclusive workshop design"
    return retrieve_relevant_context(query, k=3)
