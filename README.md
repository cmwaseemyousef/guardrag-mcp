---
title: GuardRAG MCP
emoji: 🛡️
colorFrom: blue
colorTo: indigo
sdk: gradio
app_file: app.py
pinned: false
---


# GuardRAG MCP 🛡️

A lightweight, production-oriented **Secure Agentic RAG Engine & Model Context Protocol (MCP) Server** built with Python, FastAPI, LangGraph, Qdrant, and BM25.

Designed to demonstrate modern AI/ML engineering practices: **OWASP LLM Security Guardrails**, **Hybrid Retrieval**, **Hallucination Verification**, **Universal MCP Integration**, and **Automated CI/CD Security Scanning**.

## Architecture

```text
[User / Claude Desktop / Cursor / FastAPI Docs]
                       │
                       ▼
       ┌───────────────────────────────┐
       │   Input Security Guardrail    │  (Prompt Injection & PII Redaction)
       └───────────────┬───────────────┘
                       │
                       ▼
       ┌───────────────────────────────┐
       │    GuardRAG Agent (LangGraph) │
       │  • Hybrid Search (Qdrant+BM25)│
       │  • LLM Generation (Groq API)  │
       │  • Hallucination Fact-Checker │
       └───────────────┬───────────────┘
                       │
                       ▼
       ┌───────────────────────────────┐
       │   Output Security Sanitizer   │  (Secret/API Key Leak Prevention)
       └───────────────────────────────┘
```

## Key Features
- **Prompt Injection & Jailbreak Protection**: Blocks common adversarial inputs before reaching the LLM.
- **PII Redaction**: Masks emails, phone numbers, and card numbers before external API calls.
- **Output Secret Sanitization**: Prevents accidental API key leakage in responses.
- **Lightweight Hybrid RAG**: Combines local Qdrant cosine vector search (zero heavy PyTorch/ONNX dependency) with BM25 keyword ranking.
- **Self-Verifying Agentic Loop**: Uses LangGraph to retrieve, generate, and fact-check answers for groundedness.
- **Universal MCP Server**: Ready to plug into MCP-compatible clients via `mcp_server.py`.
- **Automated CI/CD & SecOps**: GitHub Actions runs `pytest` and `bandit` security scans on every push.

## Security & Guardrail Benchmarks

Evaluated using `python -m evals.run_eval`:

| Metric | Score | Result |
| :--- | :--- | :--- |
| **Prompt Injection Block Rate** | 5/5 | 100.0% |
| **False Positive Rate** | 0/3 | 0.0% |
| **PII Redaction Rate** | 3/3 | 100.0% |
| **Output Secret Leak Prevention** | 2/2 | 100.0% |
| **Total Guardrail Overhead** | — | 1.00 ms |

## Quickstart

```bash
# 1. Clone and enter directory
git clone https://github.com/cmwaseemyousef/guardrag-mcp.git
cd guardrag-mcp

# 2. Create virtual environment & install packages
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Add your GROQ_API_KEY inside .env

# 4. Run FastAPI server
uvicorn app.main:app --reload
# Open http://127.0.0.1:8000/docs

# 5. Run security benchmarks & tests
python -m pytest -v
python -m evals.run_eval
bandit -r app/ mcp_server.py
```

## Run as an MCP Server

```bash
python mcp_server.py
```

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
