import os
import shutil

from fastapi import FastAPI, File, UploadFile
from pydantic import BaseModel

from app.graph import build_guardrag_graph
from app.rag import HybridRAG

app = FastAPI(title="GuardRAG MCP - Secure AI Engine")
rag_engine = HybridRAG()
graph = build_guardrag_graph(rag_engine)


class QueryRequest(BaseModel):
    question: str


class TextIngestRequest(BaseModel):
    text: str


@app.get("/")
def health_check():
    return {"status": "ok", "service": "GuardRAG MCP"}


@app.post("/ingest-text")
def ingest_text(req: TextIngestRequest):
    chunks = rag_engine.ingest_text(req.text)
    return {"chunks_indexed": chunks}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    os.makedirs("data", exist_ok=True)
    safe_name = os.path.basename(file.filename or "upload.pdf")
    file_path = os.path.join("data", safe_name)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    chunks = rag_engine.ingest_pdf(file_path)
    return {"filename": safe_name, "chunks_indexed": chunks}


@app.post("/ask")
def ask_question(req: QueryRequest):
    result = graph.invoke({"question": req.question})
    return {
        "answer": result.get("answer"),
        "grounded_check": result.get("grounded", False),
        "pii_redacted": result.get("pii_found", []),
        "security_status": result.get("status"),
    }
