"""RAG retrieval: query ChromaDB collections with source attribution."""

from backend.rag.chroma_client import get_collection


def search(collection_name: str, query: str, n_results: int = 5) -> list[dict]:
    """Search a specific collection and return results with metadata."""
    collection = get_collection(collection_name)

    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count()),
    )

    formatted = []
    for i in range(len(results["ids"][0])):
        formatted.append({
            "id": results["ids"][0][i],
            "text": results["documents"][0][i],
            "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
            "distance": results["distances"][0][i] if results["distances"] else None,
        })

    return formatted


def search_cpa(query: str, n_results: int = 5) -> list[dict]:
    return search("cpa_literature", query, n_results)


def search_theory(query: str, n_results: int = 5) -> list[dict]:
    return search("theory_papers", query, n_results)


def format_context(results: list[dict]) -> str:
    """Format search results into a context string for the LLM."""
    if not results:
        return "No relevant documents found."

    parts = []
    for i, r in enumerate(results, 1):
        source = r["metadata"].get("filename", "Unknown")
        authors = r["metadata"].get("authors", "")
        year = r["metadata"].get("year", "")
        citation = f"{authors} ({year})" if authors and year else source
        parts.append(f"[Source {i}: {citation}]\n{r['text']}\n")

    return "\n---\n".join(parts)
