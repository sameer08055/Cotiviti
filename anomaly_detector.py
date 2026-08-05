"""
anomaly_detector.py
Simple check: how often does each provider bill the most expensive code,
compared to everyone else? No LLM needed for this part.
"""

import pandas as pd

HIGH_CODE = "99215"
Z_CUTOFF = 2.0


def load_claims():
    return pd.read_csv("data/claims.csv", dtype={"procedure_code": str, "provider_id": str})


def score_providers(df):
    df["is_high"] = (df["procedure_code"] == HIGH_CODE).astype(int)
    rate = df.groupby("provider_id")["is_high"].mean()

    z = (rate - rate.mean()) / rate.std()

    result = pd.DataFrame({"upcoding_rate": rate, "z_score": z})
    result["flagged"] = result["z_score"] >= Z_CUTOFF
    return result


if __name__ == "__main__":
    df = load_claims()
    scores = score_providers(df)
    flagged = scores[scores["flagged"]]
    print(f"Flagged {len(flagged)} provider(s):")
    print(flagged)