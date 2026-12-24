from mcp.server.mcpserver import MCPServer

from app.graph import build_guardrag_graph
from app.rag import HybridRAG

mcp = MCPServer("GuardRAG")
rag_engine = HybridRAG()
graph = build_guardrag_graph(rag_engine)


@mcp.tool()
def ingest_document_text(text: str) -> str:
    """Ingest raw text into GuardRAG's local hybrid vector + BM25 store."""
    chunks = rag_engine.ingest_text(text)
    return f"Indexed {chunks} chunk(s) into GuardRAG."


@mcp.tool()
def ask_guardrag(question: str) -> dict:
    """Ask a question securely with prompt-injection blocking, PII redaction, and hallucination grading."""
    result = graph.invoke({"question": question})
    return {
        "answer": result.get("answer"),
        "grounded_check": result.get("grounded", False),
        "pii_redacted": result.get("pii_found", []),
        "security_status": result.get("status"),
    }


if __name__ == "__main__":
    mcp.run()
