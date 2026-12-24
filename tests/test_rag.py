from app.rag import HybridRAG


def test_ingest_and_hybrid_search():
    rag = HybridRAG(collection_name="test_collection")
    sample_text = (
        "GuardRAG is a secure, self-correcting Retrieval-Augmented Generation engine. "
        "It uses prompt injection guards, PII masking, Qdrant vector search, and BM25 keyword search. "
        "It also exposes a Model Context Protocol (MCP) server for AI agents."
    )
    count = rag.ingest_text(sample_text)
    assert count >= 1

    results = rag.hybrid_search("What does GuardRAG use for security?", top_k=1)
    assert len(results) == 1
    assert "prompt injection" in results[0].lower()
