"""
generate_data.py
Makes fake claims data for 20 providers. One provider (PRV-005) is rigged
to overbill using the most expensive procedure code way more than normal.
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)

CODES = ["99213", "99214", "99215", "93000", "80053"]
HIGH_CODE = "99215"
FRAUD_PROVIDER = "PRV-005"

rows = []
claim_id = 1

for i in range(1, 21):
    provider = f"PRV-{i:03d}"
    for _ in range(200):  # 200 claims per provider
        if provider == FRAUD_PROVIDER and rng.random() < 0.85:
            code = HIGH_CODE
        else:
            code = rng.choice(CODES)

        rows.append({
            "claim_id": f"CLM-{claim_id:05d}",
            "provider_id": provider,
            "procedure_code": code,
            "billed_amount": round(rng.uniform(50, 200), 2),
        })
        claim_id += 1

df = pd.DataFrame(rows)
df.to_csv("data/claims.csv", index=False)
print(f"Wrote {len(df)} claims. Rigged provider: {FRAUD_PROVIDER}")