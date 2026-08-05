"""
explanations.py
One fake written explanation. Note it doesn't match the real number --
that mismatch is the actual thing the LLM has to catch.
"""

EXPLANATIONS = {
    "PRV-005": "Our clinic sees a lot of complex, elderly patients, so maybe "
                "30% of our visits are billed at the highest complexity level.",
}


def get_explanation(provider_id):
    return EXPLANATIONS.get(provider_id, "No explanation on file.")