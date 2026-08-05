"""
graph.py
The agent: gather evidence (no LLM), analyze (LLM makes a call), then
critique (LLM checks the call against a fixed list of legit reasons).
Straight-through pipeline -- no revision loop. This keeps the demo to the
main functions: tool use, grounded reasoning, and one self-check step.
"""

import json
from typing import TypedDict
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from tools import get_provider_profile, check_policy, get_provider_explanation

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

LEGIT_REASONS = [
    "the provider's patients are genuinely sicker/higher case-mix than peers",
    "the sample size is too small to be sure",
]


class CaseState(TypedDict):
    provider_id: str
    evidence: dict
    verdict: str
    reasoning: str
    critique_feedback: str


def gather_evidence(state: CaseState) -> CaseState:
    profile = json.loads(get_provider_profile.invoke({"provider_id": state["provider_id"]}))
    policy = json.loads(check_policy.invoke({}))
    explanation = get_provider_explanation.invoke({"provider_id": state["provider_id"]})

    state["evidence"] = {"profile": profile, "policy": policy, "provider_explanation": explanation}
    return state


def analyze(state: CaseState) -> CaseState:
    prompt = f"""Evidence: {json.dumps(state['evidence'])}
Check if the provider's written explanation actually matches the real numbers.
Reply with:
VERDICT: FRAUD, NOT_FRAUD, or UNCLEAR
REASONING: 2 sentences citing the real numbers."""

    response = llm.invoke(prompt).content
    verdict = "UNCLEAR"
    for line in response.splitlines():
        if line.upper().startswith("VERDICT:"):
            verdict = line.split(":", 1)[1].strip()

    state["verdict"] = verdict
    state["reasoning"] = response
    return state


def critique(state: CaseState) -> CaseState:
    reasons = "\n".join(f"- {r}" for r in LEGIT_REASONS)
    prompt = f"""Verdict: {state['verdict']}
Reasoning: {state['reasoning']}
Legit reasons a flag could be innocent:
{reasons}
If verdict is FRAUD and a relevant reason above wasn't ruled out, reply "FLAG: <why>".
Otherwise reply "OK: looks reasonable"."""

    state["critique_feedback"] = llm.invoke(prompt).content
    return state


def build_graph():
    g = StateGraph(CaseState)
    g.add_node("gather", gather_evidence)
    g.add_node("analyze", analyze)
    g.add_node("critique", critique)
    g.set_entry_point("gather")
    g.add_edge("gather", "analyze")
    g.add_edge("analyze", "critique")
    g.add_edge("critique", END)
    return g.compile()


def investigate(provider_id: str) -> dict:
    app = build_graph()
    return app.invoke({"provider_id": provider_id, "evidence": {}, "verdict": "",
                        "reasoning": "", "critique_feedback": ""})