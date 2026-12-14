# Segment and Experiment Recommender

[![Open the demo in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/FathyIterates/segment-experiment-recommender/blob/main/Recommender_Demo.ipynb)

An LLM agent that turns trial, enrichment, propensity, product, sales and lifecycle data into segment recommendations and a ranked experiment backlog for a sales-led B2B SaaS free trial. Built on synthetic data for a fictional company, DadosPoesia (ETL and analytics, AI governance, AI agent builder; 14-day trial; conversion happens when Sales creates an opportunity).

The design rule: **code does the math, the LLM does the reasoning, a person makes the call.**

**Full write-up:** [design, human review points and results (PDF)](writeup.pdf)

## Run the demo

Click **Open in Colab** above. The notebook pulls this repo, so there is nothing to download. Every step runs without an API key except the live agent call; for that, add your own Anthropic API key in Colab Secrets as `ANTHROPIC_API_KEY`.

## How it runs

```
data/*.csv  ->  analyze.py  ->  output/summary.json  ->  Claude + prompts/  ->  output/recommendations.md  ->  check_citations.py  ->  human review  ->  write-back
```

1. `generate_data.py` creates six synthetic source tables in `data/`.
2. `analyze.py` joins them, runs data-quality checks, builds the fit x behavior grid, scans for significant drivers (two-proportion z-tests with Benjamini-Hochberg correction), checks the fit model's calibration, flags leakage and unreliable email opens, and builds an experiment sizing grid. Output: `output/summary.json`.
3. `run_agent.py` sends `summary.json`, the playbook and any decision log to Claude with `prompts/system_prompt.md`, and writes `output/recommendations.md`.
4. `check_citations.py` confirms that every number in the recommendations is cited and matches `summary.json`. It exits non-zero on any failure, so it can gate the workflow.

```bash
pip install pandas scipy anthropic
python generate_data.py
export ANTHROPIC_API_KEY=...
python run_agent.py
```

The included `output/recommendations.md` is a live run of `run_agent.py` through the Anthropic API (in Google Colab). All 156 citations pass `check_citations.py`.

Testing changed three things before that run passed. The first live run ran out of output room and used shorthand citation paths, so 70 of 74 citations failed; the fix was a larger token limit with streaming and a stricter citation format in the prompt. The checker then flagged three correct numbers written without commas, which was a bug in the checker, now fixed.

## Source tables

| File | Stands in for | Key fields |
|---|---|---|
| `signups.csv` | Sign-up form | role, use case, self-reported size and industry, source, email type |
| `enrichment_6sense.csv` | 6sense | employee band, buying stage, intent score, profile fit (account level) |
| `propensity_madkudu.csv` | MadKudu | customer fit score and segment |
| `product_usage_14d.csv` | Product analytics | active days, connected a source, reached first value, invited a teammate |
| `sales_outreach.csv` | Sales engagement and CRM | SDR sequence, early touches, meeting, opportunity, closed won, ACV |
| `lifecycle_engagement.csv` | Marketing automation | nurture track, email sends, opens, clicks, in-app messages, unsubscribes |

## Planted patterns (the evaluation set)

The data has known answers, so the agent can be scored. A good run should find all of these:

1. MadKudu under-scores the AI governance buyer (IT / Governance titles, regulated industries), so low-fit governance users convert far above other low-fit users and rarely get SDR coverage.
2. Many high-fit users connect a data source and stall before first value.
3. Six or more SDR touches in the first three days lowers practitioners' first-value rate and raises unsubscribes.
4. Teammate invites mark much higher conversion.
5. About 45% of users have machine-inflated email opens; clicks are the usable signal.
6. `meeting_booked` and `replied` leak the outcome and must be excluded.
7. 37 duplicate rows in the lifecycle table; no 6sense match for personal emails.

## Files

```
generate_data.py         synthetic data
analyze.py               analysis layer (all calculations)
run_agent.py             runs analysis, calls Claude, runs the citation check
check_citations.py       QA gate for cited numbers
prompts/system_prompt.md agent instructions and hard rules
prompts/playbook.md      plays by segment and experiment rules (team-owned)
output/summary.json      analysis output the LLM reads
output/recommendations.md live sample run
Recommender_Demo.ipynb   step-by-step demo notebook (Colab)
```

All data is fabricated. DadosPoesia is not a real company.
