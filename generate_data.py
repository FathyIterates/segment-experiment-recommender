"""
Generate synthetic trial data for DadosPoesia, a fictional B2B SaaS company
(ETL and analytics, AI governance, AI agent builder). 14-day free trial,
sales-led conversion only: a trial converts when Sales creates an opportunity.

Writes six source tables to ./data, one per system a real team would pull from:
  signups.csv               sign-up form attributes (product database / form tool)
  enrichment_6sense.csv     firmographics, buying stage, intent (6sense)
  propensity_madkudu.csv    fit score and segment (MadKudu)
  product_usage_14d.csv     trial behavior summary (product analytics)
  sales_outreach.csv        SDR sequences, meetings, opportunities (CRM / sales engagement)
  lifecycle_engagement.csv  email and in-app engagement (marketing automation)

All data is fabricated. Patterns are planted on purpose so the agent has
something real to find; see README for what was planted.
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
N = 4000
OUT = Path(__file__).parent / "data"
OUT.mkdir(exist_ok=True)

def pick(options, probs, size=None):
    probs = np.array(probs, dtype=float)
    return rng.choice(options, p=probs / probs.sum(), size=size)

def sigmoid(x):
    return 1 / (1 + np.exp(-x))

# ---------------------------------------------------------------- sign-ups
user_id = np.array([f"U{100000 + i}" for i in range(N)])
signup_date = pd.to_datetime("2026-06-01") + pd.to_timedelta(rng.integers(0, 183, N), unit="D")

email_type = pick(["business", "personal"], [0.82, 0.18], N)

roles = ["Data Engineer", "Data Analyst", "Analytics Manager", "Head of Data",
         "ML/AI Engineer", "IT / Governance", "Other"]
role = pick(roles, [0.25, 0.22, 0.13, 0.08, 0.11, 0.11, 0.10], N)

use_case_by_role = {
    "Data Engineer":     (["ETL pipelines", "BI & analytics", "AI agent builder", "AI governance"], [0.70, 0.12, 0.13, 0.05]),
    "Data Analyst":      (["ETL pipelines", "BI & analytics", "AI agent builder", "AI governance"], [0.25, 0.65, 0.07, 0.03]),
    "Analytics Manager": (["ETL pipelines", "BI & analytics", "AI agent builder", "AI governance"], [0.30, 0.50, 0.10, 0.10]),
    "Head of Data":      (["ETL pipelines", "BI & analytics", "AI agent builder", "AI governance"], [0.35, 0.25, 0.15, 0.25]),
    "ML/AI Engineer":    (["ETL pipelines", "BI & analytics", "AI agent builder", "AI governance"], [0.15, 0.05, 0.70, 0.10]),
    "IT / Governance":   (["ETL pipelines", "BI & analytics", "AI agent builder", "AI governance"], [0.08, 0.05, 0.07, 0.80]),
    "Other":             (["ETL pipelines", "BI & analytics", "AI agent builder", "AI governance"], [0.30, 0.40, 0.20, 0.10]),
}
use_case = np.array([pick(*use_case_by_role[r]) for r in role])

sizes = ["1-50", "51-200", "201-1000", "1001-5000", "5000+"]
company_size = pick(sizes, [0.28, 0.24, 0.22, 0.15, 0.11], N)
company_size = np.where(email_type == "personal",
                        pick(sizes, [0.55, 0.20, 0.12, 0.08, 0.05], N), company_size)
size_rank = np.array([sizes.index(s) for s in company_size])

industries = ["Financial Services", "Healthcare", "Tech / Software", "Retail & E-commerce",
              "Manufacturing", "Public Sector", "Other"]
industry = pick(industries, [0.17, 0.12, 0.26, 0.13, 0.11, 0.06, 0.15], N)
regulated = np.isin(industry, ["Financial Services", "Healthcare", "Public Sector"])

# AI governance buyers skew to regulated industries and larger companies
gov = use_case == "AI governance"
industry = np.where(gov & (rng.random(N) < 0.45),
                    pick(["Financial Services", "Healthcare", "Public Sector"], [0.5, 0.35, 0.15], N), industry)
regulated = np.isin(industry, ["Financial Services", "Healthcare", "Public Sector"])

sources = ["Organic search", "Paid search", "Webinar", "Review site", "Partner referral", "Product Hunt / community"]
signup_source = pick(sources, [0.30, 0.24, 0.12, 0.12, 0.10, 0.12], N)
region = pick(["North America", "EMEA", "LATAM", "APAC"], [0.55, 0.25, 0.10, 0.10], N)

# Accounts: ~15% of users share an account with a colleague
n_accounts = int(N * 0.86)
account_id = np.array([f"A{50000 + i}" for i in rng.integers(0, n_accounts, N)])
account_id = np.where(rng.random(N) < 0.72, np.array([f"A{70000 + i}" for i in range(N)]), account_id)

signups = pd.DataFrame({
    "user_id": user_id, "account_id": account_id, "signup_date": signup_date.date,
    "email_type": email_type, "role": role, "primary_use_case": use_case,
    "company_size_selfreported": company_size, "industry_selfreported": industry,
    "signup_source": signup_source, "region": region,
})

# -------------------------------------------------------------- latent truth
senior = np.isin(role, ["Head of Data", "Analytics Manager"])
true_fit = (0.55 * size_rank + 0.6 * senior + 0.5 * regulated
            + 0.9 * (email_type == "business") + 0.8 * gov
            + rng.normal(0, 0.6, N))
true_fit = (true_fit - true_fit.mean()) / true_fit.std()

intent_latent = 0.5 * true_fit + rng.normal(0, 0.9, N) + 0.4 * (signup_source == "Webinar")

# ------------------------------------------------------------------- 6sense
matched = (email_type == "business") & (rng.random(N) < 0.91)
stages = ["Target", "Awareness", "Consideration", "Decision", "Purchase"]
stage_idx = np.clip(np.round(1.6 + 1.1 * intent_latent + rng.normal(0, 0.5, N)), 0, 4).astype(int)
band_noise = np.clip(size_rank + rng.choice([-1, 0, 0, 0, 0, 1], N), 0, 4)
emp_bands = ["<50", "50-199", "200-999", "1,000-4,999", "5,000+"]
sixsense = pd.DataFrame({
    "account_id": account_id,
    "employee_band_6s": np.array(emp_bands)[band_noise],
    "buying_stage": np.array(stages)[stage_idx],
    "intent_score": np.clip(np.round(50 + 18 * intent_latent + rng.normal(0, 8, N)), 1, 99).astype(int),
    "profile_fit": pick(["Strong", "Moderate", "Weak"], [1, 1, 1], N),
    "top_intent_topic": np.where(gov, pick(["AI governance", "Model risk management", "Data lineage"], [0.5, 0.3, 0.2], N),
                          np.where(use_case == "AI agent builder", pick(["AI agents", "LLM ops", "Data pipelines"], [0.5, 0.3, 0.2], N),
                                   pick(["ETL tools", "Data pipelines", "BI tools", "Data warehouse"], [0.3, 0.3, 0.25, 0.15], N))),
})
pf = np.where(true_fit > 0.5, "Strong", np.where(true_fit > -0.4, "Moderate", "Weak"))
sixsense["profile_fit"] = np.where(rng.random(N) < 0.8, pf, sixsense["profile_fit"])
sixsense = sixsense[matched].drop_duplicates("account_id").reset_index(drop=True)

# ----------------------------------------------------------------- MadKudu
# The fit model was trained on historical ETL buyers. It rewards size, seniority,
# business email and data titles. It has not learned the AI governance buyer:
# IT / Governance titles and the governance use case score low.  (PLANTED)
mk_raw = (0.65 * size_rank + 0.7 * senior + 0.9 * (email_type == "business")
          + 0.4 * np.isin(role, ["Data Engineer", "Head of Data"])
          - 0.9 * (role == "IT / Governance") - 0.6 * gov
          + 0.3 * regulated + rng.normal(0, 0.55, N))
mk_score = np.clip(np.round(100 * sigmoid(1.1 * (mk_raw - 1.9))), 1, 99).astype(int)
mk_segment = np.select([mk_score >= 80, mk_score >= 60, mk_score >= 35], ["very good", "good", "medium"], "low")
madkudu = pd.DataFrame({"user_id": user_id, "customer_fit_score": mk_score, "customer_fit_segment": mk_segment})

# ------------------------------------------------------- sales routing (pre-activation)
# Routing rule: MadKudu fit >= 60 gets an SDR sequence within 48 hours. Others rarely.
in_seq = np.where(mk_score >= 60, rng.random(N) < 0.88, rng.random(N) < 0.07)
touches_first_3d = np.where(in_seq, rng.integers(1, 9, N), 0)

# -------------------------------------------------------------- product usage
practitioner = np.isin(role, ["Data Engineer", "Data Analyst", "ML/AI Engineer"])
act_latent = (0.35 * practitioner + 0.25 * true_fit + 0.3 * (signup_source == "Webinar")
              - 0.35 * (signup_source == "Product Hunt / community")
              + 0.2 * (use_case == "AI governance")
              + rng.normal(0, 1.0, N))
# Heavy early SDR outreach pulls practitioners out of the product (PLANTED)
act_latent -= 0.55 * (practitioner & (touches_first_3d >= 6))

connected_source = rng.random(N) < sigmoid(0.9 + 1.2 * act_latent)
# Stall point: connecting a source but never reaching first value (PLANTED, worst for ETL)
p_value = sigmoid(-0.2 + 1.4 * act_latent - 0.6 * (use_case == "ETL pipelines"))
reached_first_value = connected_source & (rng.random(N) < p_value)
core_action = {"ETL pipelines": "ran_first_pipeline", "BI & analytics": "published_dashboard",
               "AI governance": "created_governance_policy", "AI agent builder": "deployed_agent"}
invited_teammate = reached_first_value & (rng.random(N) < sigmoid(-1.2 + 0.8 * act_latent + 0.5 * senior))
active_days = np.clip(np.round(1 + 2.4 * sigmoid(act_latent) * 4
                               + 2.5 * reached_first_value + 1.5 * invited_teammate
                               + rng.normal(0, 1.2, N)), 1, 14).astype(int)
days_to_first_value = np.where(reached_first_value,
                               np.clip(np.round(rng.gamma(2.0, 1.6, N) + 1 - 0.6 * act_latent), 1, 14), np.nan)
product = pd.DataFrame({
    "user_id": user_id,
    "active_days_14d": active_days,
    "connected_data_source": connected_source,
    "reached_first_value": reached_first_value,
    "first_value_action": np.where(reached_first_value, [core_action[u] for u in use_case], ""),
    "days_to_first_value": days_to_first_value,
    "invited_teammate": invited_teammate,
    "sessions_14d": np.clip(np.round(active_days * rng.uniform(1.2, 2.6, N)), 1, None).astype(int),
})

# ----------------------------------------------------------- conversion truth
stage_boost = np.where(np.isin(np.array(stages)[stage_idx], ["Decision", "Purchase"]), 0.6, 0.0)
opp_logit = (-5.0 + 1.0 * true_fit + 1.5 * reached_first_value + 0.9 * invited_teammate
             + 0.12 * active_days + stage_boost * matched
             + 0.9 * in_seq)  # sales coverage matters in a sales-led motion
p_opp = sigmoid(opp_logit)
opp_created = rng.random(N) < p_opp
closed_won = opp_created & (rng.random(N) < sigmoid(-0.7 + 0.5 * true_fit + 0.5 * invited_teammate))

# Meetings: almost every opp follows a meeting (this is the leakage trap, PLANTED)
meeting_booked = opp_created | (rng.random(N) < np.where(in_seq, 0.08, 0.02))
replied = meeting_booked | (in_seq & (rng.random(N) < 0.12))
total_touches = np.where(in_seq, touches_first_3d + rng.integers(2, 8, N), np.where(opp_created, rng.integers(1, 4, N), 0))
acv = np.where(closed_won, np.round(rng.lognormal(np.log(18000) + 0.35 * true_fit, 0.45, N), -2), np.nan)
sales = pd.DataFrame({
    "user_id": user_id,
    "sdr_sequence": np.where(in_seq, pick(["Trial - Standard", "Trial - Enterprise"], [0.6, 0.4], N), ""),
    "touches_first_3d": touches_first_3d,
    "total_touches": total_touches,
    "replied": replied,
    "meeting_booked": meeting_booked,
    "opportunity_created": opp_created,
    "closed_won": closed_won,
    "acv_usd": acv,
})

# ------------------------------------------------------------- lifecycle
emails_sent = rng.integers(6, 10, N)
mpp = rng.random(N) < 0.45   # Apple Mail Privacy Protection inflates opens (PLANTED)
open_rate = np.where(mpp, rng.uniform(0.85, 1.0, N), np.clip(0.30 + 0.08 * act_latent + rng.normal(0, 0.12, N), 0, 1))
emails_opened = np.round(emails_sent * open_rate).astype(int)
click_rate = np.clip(0.04 + 0.035 * act_latent + rng.normal(0, 0.03, N), 0, 0.5)
emails_clicked = np.minimum(np.round(emails_sent * click_rate * 1.8).astype(int), emails_opened)
inapp_seen = np.clip(np.round(active_days * 0.8 + rng.normal(0, 1, N)), 0, None).astype(int)
inapp_clicked = np.minimum(np.round(inapp_seen * np.clip(0.18 + 0.06 * act_latent, 0.02, 0.6)).astype(int), inapp_seen)
unsub = rng.random(N) < (0.03 + 0.06 * (touches_first_3d >= 6))
track = {"ETL pipelines": "Nurture - Pipelines", "BI & analytics": "Nurture - Analytics",
         "AI governance": "Nurture - Generic", "AI agent builder": "Nurture - Agents"}
lifecycle = pd.DataFrame({
    "user_id": user_id,
    "nurture_track": [track[u] for u in use_case],
    "emails_sent": emails_sent, "emails_opened": emails_opened, "emails_clicked": emails_clicked,
    "inapp_messages_seen": inapp_seen, "inapp_messages_clicked": inapp_clicked,
    "unsubscribed": unsub,
})
# Duplicate rows from a sync issue (PLANTED data-quality problem)
lifecycle = pd.concat([lifecycle, lifecycle.sample(37, random_state=1)], ignore_index=True)

# ------------------------------------------------------------------ write
signups.to_csv(OUT / "signups.csv", index=False)
sixsense.to_csv(OUT / "enrichment_6sense.csv", index=False)
madkudu.to_csv(OUT / "propensity_madkudu.csv", index=False)
product.to_csv(OUT / "product_usage_14d.csv", index=False)
sales.to_csv(OUT / "sales_outreach.csv", index=False)
lifecycle.to_csv(OUT / "lifecycle_engagement.csv", index=False)
print(f"users={N} opp_rate={opp_created.mean():.3f} won_rate={closed_won.mean():.3f} "
      f"first_value={reached_first_value.mean():.3f} in_seq={in_seq.mean():.3f}")
