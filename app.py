import gradio as gr
import spaces
from app.graph import build_guardrag_graph
from app.rag import HybridRAG

rag_engine = HybridRAG()
graph = build_guardrag_graph(rag_engine)


@spaces.GPU
def _dummy_gpu():
    pass


def ingest_doc(text: str):
    if not text.strip():
        return "⚠️ Please enter some text to ingest."
    chunks = rag_engine.ingest_text(text)
    return f"✅ Successfully indexed {chunks} chunk(s) into Qdrant + BM25."


def ask_guardrag(question: str):
    if not question.strip():
        return "Please enter a question.", "", ""
    result = graph.invoke({"question": question})
    answer = result.get("answer", "")
    status = result.get("status", "Unknown")
    pii = ", ".join(result.get("pii_found", [])) or "None"
    grounded = "Yes ✅" if result.get("grounded") else "No ⚠️"
    meta = f"**Status:** {status} | **Grounded Check:** {grounded} | **PII Redacted:** {pii}"
    return answer, meta, status


with gr.Blocks(title="GuardRAG MCP - Secure Agentic RAG") as demo:
    gr.Markdown("# 🛡️ GuardRAG MCP — Secure Agentic RAG Demo")
    gr.Markdown(
        "Test **Prompt Injection Blocking**, **PII Redaction**, **Hybrid Search (Qdrant + BM25)**, "
        "and **LangGraph Hallucination Verification** right in your browser."
    )

    with gr.Row():
        with gr.Column():
            doc_input = gr.Textbox(
                label="1. Ingest Knowledge Base Text",
                placeholder="Paste any text/document here...",
                lines=5,
                value=(
                    "GuardRAG MCP uses Qdrant for vector search and BM25 for keyword search. "
                    "It is built with Python, FastAPI, LangGraph, and Groq API."
                ),
            )
            ingest_btn = gr.Button("Ingest Document", variant="primary")
            ingest_output = gr.Textbox(label="Ingestion Status", interactive=False)

        with gr.Column():
            q_input = gr.Textbox(
                label="2. Ask a Question (or try a Prompt Injection / PII test)",
                placeholder="e.g. What does GuardRAG MCP use for search?",
                lines=2,
            )
            ask_btn = gr.Button("Ask GuardRAG", variant="primary")
            ans_output = gr.Markdown(label="Answer")
            meta_output = gr.Markdown(label="Security & Verification Details")

    ingest_btn.click(ingest_doc, inputs=doc_input, outputs=ingest_output)
    ask_btn.click(ask_guardrag, inputs=q_input, outputs=[ans_output, meta_output, gr.Textbox(visible=False)])

demo.launch()
