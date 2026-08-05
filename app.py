"""
app.py
Simple demo UI. Run with: streamlit run app.py
"""

import streamlit as st
from anomaly_detector import load_claims, score_providers
from graph import investigate

st.title("Payment Integrity Investigator")
st.caption("Statistical detector + LangGraph agent with a self-check step")

df = load_claims()
scores = score_providers(df)
flagged = scores[scores["flagged"]]

st.subheader(f"Step 1: {len(flagged)} of {len(scores)} providers flagged")
st.dataframe(flagged)

st.subheader("Step 2: Agent investigation")
provider = st.selectbox("Pick a flagged provider:", flagged.index.tolist())

if st.button("Investigate"):
    with st.spinner("Gathering evidence, analyzing, critiquing..."):
        result = investigate(provider)

    st.metric("Verdict", result["verdict"])
    st.write("**Evidence:**")
    st.json(result["evidence"])
    st.write("**Reasoning:**")
    st.info(result["reasoning"])
    st.write("**Self-check:**")
    st.warning(result["critique_feedback"])