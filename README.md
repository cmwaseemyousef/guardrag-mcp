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

Key Features
Prompt Injection & Jailbreak Protection: Blocks common adversarial inputs before reaching the LLM.
PII Redaction: Masks emails, phone numbers, and card numbers before external API calls.
Output Secret Sanitization: Prevents accidental API key leakage in responses.
Lightweight Hybrid RAG: Combines local Qdrant cosine vector search (zero heavy PyTorch/ONNX dependency) with BM25 keyword ranking.
Self-Verifying Agentic Loop: Uses LangGraph to retrieve, generate, and fact-check answers for groundedness.
Universal MCP Server: Ready to plug into MCP-compatible clients via mcp_server.py.
Automated CI/CD & SecOps: GitHub Actions runs pytest and bandit security scans on every push.