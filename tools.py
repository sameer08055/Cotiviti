"""
tools.py
Two tools the agent can call. It never invents numbers -- it only reports
what these functions actually computed.
"""

import json
from langchain_core.tools import tool
from anomaly_detector import load_claims, score_providers
from policies import POLICY
from explanations import get_explanation

_df = load_claims()
_scores = score_providers(_df)


@tool
def get_provider_profile(provider_id: str) -> str:
    """Get a provider's upcoding rate, z-score vs peers, and total claims."""
    if provider_id not in _scores.index:
        return json.dumps({"error": "not found"})
    row = _scores.loc[provider_id]
    peer_avg = _scores["upcoding_rate"].mean()
    return json.dumps({
        "provider_id": provider_id,
        "upcoding_rate": round(float(row["upcoding_rate"]), 2),
        "z_score": round(float(row["z_score"]), 2),
        "peer_avg_upcoding_rate": round(float(peer_avg), 2),
    })


@tool
def check_policy() -> str:
    """Get the payment policy rule about upcoding."""
    return json.dumps(POLICY)

@tool
def get_provider_explanation(provider_id: str) -> str:
    """Get the provider's own written explanation for their billing pattern."""
    return get_explanation(provider_id)


ALL_TOOLS = [get_provider_profile, check_policy,get_provider_explanation]