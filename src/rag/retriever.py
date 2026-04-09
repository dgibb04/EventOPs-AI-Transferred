"""RAG retriever module that provides context-enriched queries for the workflow."""

from src.rag.vector_store import query_knowledge_base, load_vector_store
from src.rag.reranker import rerank_results
from src.config import RERANK_FETCH_MULTIPLIER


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


def retrieve_user_templates(pathway_id: str) -> dict:
    """
    Retrieve ALL chunks from user-uploaded template documents for a pathway.
    Templates define output structure/format so are fetched in full, not by similarity.
    """
    if not pathway_id:
        return {"context": "", "sources": []}

    vector_store = load_vector_store()
    results = vector_store.get(
        where={"$and": [
            {"pathway_id": {"$eq": pathway_id}},
            {"doc_role": {"$eq": "template"}},
            {"user_uploaded": {"$eq": True}},
        ]}
    )

    if not results["documents"]:
        return {"context": "", "sources": []}

    context_parts = []
    sources = []
    for doc, meta in zip(results["documents"], results["metadatas"]):
        source = meta.get("source", "Unknown")
        context_parts.append(f"[Template: {source}]\n{doc}")
        if source not in sources:
            sources.append(source)

    return {
        "context": "\n\n---\n\n".join(context_parts),
        "sources": sources,
    }


def retrieve_user_planning_details(pathway_id: str) -> dict:
    """
    Retrieve ALL user-uploaded chunks for a pathway regardless of role,
    specifically for the intake stage. Uses broad planning-related queries
    to surface audience, timing, venue, outcomes, and tooling details.
    """
    if not pathway_id:
        return {"context": "", "sources": []}

    planning_queries = [
        "audience attendees participants skill level background",
        "date time duration schedule timing hours",
        "venue room location capacity wifi bandwidth power",
        "learning objectives outcomes goals",
        "tools software requirements setup",
    ]

    vector_store = load_vector_store()
    seen_content = set()
    context_parts = []
    sources = []

    for query in planning_queries:
        results = vector_store.similarity_search_with_score(
            query,
            k=3,
            filter={"$and": [
                {"pathway_id": {"$eq": pathway_id}},
                {"user_uploaded": {"$eq": True}},
            ]},
        )
        for doc, _ in results:
            if doc.page_content not in seen_content:
                seen_content.add(doc.page_content)
                source = doc.metadata.get("source", "Unknown")
                context_parts.append(f"[Uploaded Document: {source}]\n{doc.page_content}")
                if source not in sources:
                    sources.append(source)

    return {
        "context": "\n\n---\n\n".join(context_parts),
        "sources": sources,
    }


def retrieve_user_content(pathway_id: str, query: str, k: int = 3) -> dict:
    """
    Retrieve relevant chunks from user-uploaded content/reference documents by similarity,
    then rerank with a cross-encoder for improved relevance ordering.
    Content docs provide domain knowledge, not structural formatting.
    """
    if not pathway_id:
        return {"context": "", "sources": []}

    vector_store = load_vector_store()
    fetch_k = k * RERANK_FETCH_MULTIPLIER
    results = vector_store.similarity_search_with_score(
        query,
        k=fetch_k,
        filter={"$and": [
            {"pathway_id": {"$eq": pathway_id}},
            {"doc_role": {"$eq": "content"}},
            {"user_uploaded": {"$eq": True}},
        ]},
    )

    if not results:
        return {"context": "", "sources": []}

    candidates = [
        {
            "content": doc.page_content,
            "source": doc.metadata.get("source", "Unknown"),
        }
        for doc, _ in results
    ]

    reranked = rerank_results(query, candidates, top_k=k)

    context_parts = []
    sources = []
    for result in reranked:
        source = result["source"]
        context_parts.append(f"[Reference: {source}]\n{result['content']}")
        if source not in sources:
            sources.append(source)

    return {
        "context": "\n\n---\n\n".join(context_parts),
        "sources": sources,
    }


def retrieve_user_content_for_decomposition(pathway_id: str | None, topic: str, k_per_query: int = 6) -> dict:
    """
    Multi-query retrieval of user-uploaded content specifically for module decomposition.

    Runs 4 targeted queries covering the key dimensions of session planning, deduplicates
    by content, then reranks the full candidate pool so the most relevant chunks surface
    regardless of which query found them.

    k_per_query controls how many candidates each query contributes before deduplication
    and reranking — higher values ensure complete session plans aren't truncated.
    """
    if not pathway_id:
        return {"context": "", "sources": []}

    decomposition_queries = [
        f"{topic} session plan agenda schedule activities order sequence",
        f"{topic} exercises role-play hands-on group work practicals",
        f"{topic} outcomes metrics success criteria deliverables participants produce",
        f"{topic} constraints requirements materials tools no technical background",
    ]

    vector_store = load_vector_store()
    doc_filter = {"$and": [
        {"pathway_id": {"$eq": pathway_id}},
        {"doc_role": {"$eq": "content"}},
        {"user_uploaded": {"$eq": True}},
    ]}

    seen_content = set()
    all_candidates = []

    for query in decomposition_queries:
        results = vector_store.similarity_search_with_score(
            query,
            k=k_per_query * RERANK_FETCH_MULTIPLIER,
            filter=doc_filter,
        )
        for doc, _ in results:
            if doc.page_content not in seen_content:
                seen_content.add(doc.page_content)
                all_candidates.append({
                    "content": doc.page_content,
                    "source": doc.metadata.get("source", "Unknown"),
                })

    if not all_candidates:
        return {"context": "", "sources": []}

    # Rerank the full deduplicated pool against a combined query, keep top k_per_query * 2
    combined_query = f"{topic} session plan activities exercises outcomes constraints"
    top_k = k_per_query * 2
    reranked = rerank_results(combined_query, all_candidates, top_k=top_k)

    context_parts = []
    sources = []
    for result in reranked:
        source = result["source"]
        context_parts.append(f"[Reference: {source}]\n{result['content']}")
        if source not in sources:
            sources.append(source)

    return {
        "context": "\n\n---\n\n".join(context_parts),
        "sources": sources,
    }
