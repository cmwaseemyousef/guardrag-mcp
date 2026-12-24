import os
from typing import List, TypedDict

from dotenv import load_dotenv
from groq import Groq
from langgraph.graph import END, StateGraph

from app.security import check_prompt_injection, redact_pii, sanitize_output

load_dotenv()

MODEL_NAME = "llama-3.1-8b-instant"


class GraphState(TypedDict, total=False):
    question: str
    safe_question: str
    context: List[str]
    answer: str
    grounded: bool
    pii_found: List[str]
    blocked: bool
    status: str


def _get_groq_client() -> Groq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is missing. Please add it to your .env file.")
    return Groq(api_key=api_key)


def build_guardrag_graph(rag_engine):
    def input_guard(state: GraphState):
        is_injection, msg = check_prompt_injection(state["question"])
        if is_injection:
            return {
                "blocked": True,
                "answer": "Security Alert: Request blocked due to potential prompt injection.",
                "pii_found": [],
                "grounded": False,
                "status": msg,
            }
        safe_q, pii_types = redact_pii(state["question"])
        return {
            "blocked": False,
            "safe_question": safe_q,
            "pii_found": pii_types,
            "status": "Input passed security checks",
        }

    def retrieve(state: GraphState):
        docs = rag_engine.hybrid_search(state["safe_question"], top_k=3)
        return {"context": docs}

    def generate(state: GraphState):
        context_docs = state.get("context", [])
        if not context_docs:
            return {
                "answer": "I don't have enough information in the provided documents.",
            }
        client = _get_groq_client()
        context_text = "\n\n---\n\n".join(context_docs)
        prompt = f"""Answer the user question ONLY using the provided context.
If the answer is not in the context, say "I don't have enough information in the provided documents."
Cite facts clearly.

Context:
{context_text}

Question: {state['safe_question']}
Answer:"""
        chat = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=0.0,
        )
        raw_answer = chat.choices[0].message.content or ""
        return {"answer": sanitize_output(raw_answer)}

    def grade_hallucination(state: GraphState):
        context_docs = state.get("context", [])
        if not context_docs:
            return {"grounded": True, "status": "No documents to verify against"}
        client = _get_groq_client()
        context_text = "\n\n".join(context_docs)
        judge_prompt = f"""You are a strict fact-checker.
Does the ANSWER rely ONLY on facts stated in the CONTEXT?
Reply with strictly YES or NO.

CONTEXT: {context_text}
ANSWER: {state['answer']}"""
        res = client.chat.completions.create(
            messages=[{"role": "user", "content": judge_prompt}],
            model=MODEL_NAME,
            temperature=0.0,
        )
        verdict = (res.choices[0].message.content or "").strip().upper()
        is_grounded = "YES" in verdict
        return {
            "grounded": is_grounded,
            "status": "Verified" if is_grounded else "Warning: Potential Hallucination",
        }

    def route_after_guard(state: GraphState):
        return END if state.get("blocked") else "retrieve"

    workflow = StateGraph(GraphState)
    workflow.add_node("input_guard", input_guard)
    workflow.add_node("retrieve", retrieve)
    workflow.add_node("generate", generate)
    workflow.add_node("grade_hallucination", grade_hallucination)

    workflow.set_entry_point("input_guard")
    workflow.add_conditional_edges(
        "input_guard", route_after_guard, {END: END, "retrieve": "retrieve"}
    )
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", "grade_hallucination")
    workflow.add_edge("grade_hallucination", END)

    return workflow.compile()
