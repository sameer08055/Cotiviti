# Payment Integrity Investigator (POC)

A small prototype for the written report's topic: **Clinical Decision Making
and Pattern Recognition in Health Care — Agentic Reasoning for Payment
Integrity.**

A statistical anomaly detector flags providers with unusual billing
patterns. A LangGraph agent then investigates each flagged provider by
calling tools to gather evidence, checking the provider's own written
explanation against the real numbers, and running a self-check step
before returning a verdict.

This uses synthetic, fake data only. No real patient, provider, or payer
information is used anywhere in this project.

## Why this exists

Real payment-integrity systems can't afford to run an LLM over every
claim — millions of claims, most of them normal. So this prototype splits
the work into two layers, on purpose:

1. **Cheap statistical triage** (`anomaly_detector.py`) — no LLM, runs
   over every provider, flags the ones worth a closer look.
2. **Expensive agent investigation** (`graph.py`) — only runs on flagged
   providers, uses an LLM to reason over evidence and check whether a
   provider's own explanation actually matches their real numbers.

## How it's structured

```
generate_data.py     -> builds synthetic claims for 20 providers, 1 rigged to overbill
anomaly_detector.py  -> z-score check: who bills the expensive code way more than peers?
policies.py          -> one fake payment policy rule the agent can cite
explanations.py       -> one fake provider explanation (deliberately doesn't match the real data)
tools.py             -> LangChain tools wrapping the above so the agent can look them up
graph.py             -> the agent: gather evidence -> analyze -> self-check
app.py               -> Streamlit demo UI
```

The pipeline is a straight-through chain, not a loop, on purpose — each
step is easy to point at and explain on its own, and it stays close to
"first principles" rather than adding more agentic complexity than the
demo needs.

**Design choice worth knowing:** the LLM never invents a number. Every
statistic it cites (upcoding rate, z-score, peer average) came from a
tool call to code that already computed it in plain Python. The LLM's
actual job is the part a hardcoded rule can't do: reading the provider's
free-text explanation and checking whether the specific number they
claim matches the real data.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

Get a free API key from **https://console.groq.com/keys**, then set it
as an environment variable (never hardcoded in any file):

```bash
export GROQ_API_KEY=gsk_your_key_here     # Windows: set GROQ_API_KEY=gsk_your_key_here
```

## Run it

```bash
python3 generate_data.py     # builds data/claims.csv (fresh synthetic data each time)
streamlit run app.py         # opens the demo in your browser
```

In the UI: Step 1 shows every provider the statistical detector flagged.
Step 2 lets you pick one and run the full agent investigation — it will
gather evidence, write a verdict + reasoning, then run a self-check
against a fixed list of legitimate explanations.

## What a run looks like

The detector flags **PRV-005** (the one rigged provider) out of 20:

```
upcoding_rate: 0.86   z_score: 4.2   flagged: True
```

PRV-005's own explanation claims "maybe 30%" of visits are billed at the
highest complexity level — but the real number is 86%. The agent's
verdict is **UNCLEAR**, and its reasoning explicitly calls out that
contradiction rather than jumping to a fraud conclusion from the
statistics alone.

## What the self-check step is actually for

The report this POC accompanies names over-flagging as the main risk of
an undisciplined reasoning chain: a system that only ever looks for
reasons something *is* fraud will keep finding them. The self-check step
is a second, separate LLM call that reads the analyst's verdict and
reasoning, and checks it against a **fixed, code-defined list** of
legitimate explanations (e.g. "the provider's patients are genuinely
sicker than peers," "the sample size is too small to be sure") — not a
vague, free-form "did I make a mistake" prompt. This was tested directly
against a deliberately extreme synthetic case (a provider claiming
"no clinical visits took place, billing is automated") and confirmed to
catch and flag an overconfident FRAUD verdict that hadn't ruled out an
alternative explanation.

## Honest limitations

- On real (synthetic) flagged data, the agent tends to land on `UNCLEAR`
  rather than a confident verdict — the evidence alone is rarely
  unambiguous enough to justify more than that, which is arguably
  correct behavior, not a bug.
- This prototype only tests one fraud pattern (upcoding) and one
  provider explanation. A real system would need many more policy rules
  and a much larger, real evidence base.
- The self-check step here is a single pass, not a loop — it flags
  concerns for a human to weigh, it doesn't automatically revise the
  verdict itself.

## Tech stack

Python · pandas/numpy · LangChain · LangGraph · Groq (Llama 3.3 70B) ·
Streamlit