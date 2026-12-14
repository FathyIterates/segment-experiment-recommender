"""
Analysis layer for the Segment and Experiment Recommender.

Code does every calculation. The LLM only reads the JSON this script writes,
so every number it cites can be traced back to a line here.

Steps
  1. Load the six source tables and run data-quality checks
  2. Join into one user-level table
  3. Build the fit x behavior grid (MadKudu fit x reached first value)
  4. Profile each cell: size, monthly volume, conversion, coverage, engagement
  5. Driver scan: which attributes lift or drag conversion inside each cell
     (two-proportion z-test, Benjamini-Hochberg correction, minimum n)
  6. Model checks: MadKudu calibration by use case, leakage, email-open reliability,
     early-outreach intensity
  7. Experiment sizing grid the LLM must use instead of estimating

Usage: python analyze.py [data_dir] [output_json]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "data"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "output" / "summary.json"
OUT.parent.mkdir(exist_ok=True)

FIT_THRESHOLD = 60          # MadKudu score that triggers SDR routing today
MIN_N = 40                  # smallest subgroup the driver scan will report
FDR = 0.05                  # false discovery rate for the driver scan
PRACTITIONERS = ["Data Engineer", "Data Analyst", "ML/AI Engineer"]


def r(x, d=3):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), d)


# ------------------------------------------------------------- 1. load + QA
tables = {
    "signups": pd.read_csv(DATA / "signups.csv", parse_dates=["signup_date"]),
    "enrichment_6sense": pd.read_csv(DATA / "enrichment_6sense.csv"),
    "propensity_madkudu": pd.read_csv(DATA / "propensity_madkudu.csv"),
    "product_usage_14d": pd.read_csv(DATA / "product_usage_14d.csv"),
    "sales_outreach": pd.read_csv(DATA / "sales_outreach.csv"),
    "lifecycle_engagement": pd.read_csv(DATA / "lifecycle_engagement.csv"),
}
qa = {"row_counts": {k: len(v) for k, v in tables.items()}, "issues": []}

for name, df in tables.items():
    key = "account_id" if name == "enrichment_6sense" else "user_id"
    dups = int(df.duplicated().sum())
    key_dups = int(df.duplicated(key).sum())
    if dups or key_dups:
        qa["issues"].append({
            "table": name, "type": "duplicate_rows",
            "detail": f"{dups} exact duplicate rows, {key_dups} duplicate {key} values; deduplicated before analysis",
        })
        tables[name] = df.drop_duplicates(key)

s = tables["signups"]
d = (s.merge(tables["propensity_madkudu"], on="user_id", how="left")
      .merge(tables["product_usage_14d"], on="user_id", how="left")
      .merge(tables["sales_outreach"], on="user_id", how="left")
      .merge(tables["lifecycle_engagement"], on="user_id", how="left")
      .merge(tables["enrichment_6sense"], on="account_id", how="left"))

match_6s = d["buying_stage"].notna()
qa["enrichment_match_rate_6sense"] = r(match_6s.mean())
qa["enrichment_match_rate_6sense_business_email"] = r(match_6s[d.email_type == "business"].mean())
qa["issues"].append({
    "table": "enrichment_6sense", "type": "coverage_gap",
    "detail": f"{(~match_6s).sum()} users ({(~match_6s).mean():.0%}) have no 6sense match; "
              f"{(d.email_type == 'personal').sum()} of all users signed up with a personal email. "
              "Intent-based findings only describe matched users.",
})
other_share = (d.role == "Other").mean()
if other_share > 0.05:
    qa["issues"].append({"table": "signups", "type": "low_quality_field",
                         "detail": f"role = 'Other' for {other_share:.0%} of users"})

span_days = (d.signup_date.max() - d.signup_date.min()).days + 1
months = span_days / 30.4
qa["date_range"] = [str(d.signup_date.min().date()), str(d.signup_date.max().date())]
qa["months_of_data"] = r(months, 1)

# ------------------------------------------------------- derived features
d["high_fit"] = d.customer_fit_score >= FIT_THRESHOLD
d["activated"] = d.reached_first_value.astype(bool)
d["in_sdr_sequence"] = d.sdr_sequence.fillna("").ne("")
d["heavy_early_outreach"] = d.touches_first_3d >= 6
d["practitioner"] = d.role.isin(PRACTITIONERS)
d["intent_decision_or_purchase"] = d.buying_stage.isin(["Decision", "Purchase"])
d["email_open_rate"] = d.emails_opened / d.emails_sent
d["email_click_rate"] = d.emails_clicked / d.emails_sent
d["likely_mpp_inflated"] = d.email_open_rate >= 0.85
d["stalled_after_connect"] = d.connected_data_source & ~d.activated

CELLS = {
    (True, True): "A. High fit, activated",
    (True, False): "B. High fit, not activated",
    (False, True): "C. Low fit, activated",
    (False, False): "D. Low fit, not activated",
}
d["cell"] = [CELLS[(f, a)] for f, a in zip(d.high_fit, d.activated)]
baseline = {"opp_rate": r(d.opportunity_created.mean()), "won_rate": r(d.closed_won.mean()),
            "first_value_rate": r(d.activated.mean()), "users": len(d),
            "monthly_signups": int(round(len(d) / months))}


# ------------------------------------------------------------- 4. profile
def profile(g):
    return {
        "users": int(len(g)),
        "share_of_signups": r(len(g) / len(d)),
        "monthly_volume": int(round(len(g) / months)),
        "opp_rate": r(g.opportunity_created.mean()),
        "won_rate": r(g.closed_won.mean()),
        "avg_acv_won_usd": r(g.acv_usd.mean(), 0),
        "first_value_rate": r(g.activated.mean()),
        "connected_source_rate": r(g.connected_data_source.mean()),
        "stalled_after_connect_rate": r(g.stalled_after_connect.mean()),
        "teammate_invite_rate": r(g.invited_teammate.mean()),
        "median_active_days": r(g.active_days_14d.median(), 1),
        "sdr_coverage": r(g.in_sdr_sequence.mean()),
        "heavy_early_outreach_rate": r(g.heavy_early_outreach.mean()),
        "email_click_rate": r(g.email_click_rate.mean()),
        "email_open_rate_raw": r(g.email_open_rate.mean()),
        "inapp_click_rate": r((g.inapp_messages_clicked.sum() / max(g.inapp_messages_seen.sum(), 1))),
        "unsubscribe_rate": r(g.unsubscribed.mean()),
        "top_roles": {k: r(v) for k, v in g.role.value_counts(normalize=True).head(3).items()},
        "top_use_cases": {k: r(v) for k, v in g.primary_use_case.value_counts(normalize=True).head(3).items()},
    }


grid = {c: profile(g) for c, g in d.groupby("cell")}


# --------------------------------------------------------- 5. driver scan
def two_prop(x1, n1, x2, n2):
    p = (x1 + x2) / (n1 + n2)
    se = np.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    if se == 0:
        return 1.0
    z = (x1 / n1 - x2 / n2) / se
    return float(2 * (1 - norm.cdf(abs(z))))


SCAN_COLS = ["role", "primary_use_case", "company_size_selfreported", "industry_selfreported",
             "signup_source", "region", "email_type", "buying_stage", "invited_teammate",
             "connected_data_source", "in_sdr_sequence", "heavy_early_outreach"]
# nurture_track is left out: it is assigned 1:1 from primary_use_case, so it would duplicate every use-case finding
LEAKY = ["meeting_booked", "replied", "total_touches", "closed_won", "acv_usd"]

rows = []
for cell, g in d.groupby("cell"):
    for col in SCAN_COLS:
        for val, sub in g.groupby(col, dropna=True):
            if isinstance(val, (bool, np.bool_)) and not val:
                continue  # the False side of a flag mirrors the True side
            rest = g[g[col] != val]
            if len(sub) < MIN_N or len(rest) < MIN_N:
                continue
            for metric in ["opportunity_created", "reached_first_value"]:
                x1, x2 = sub[metric].sum(), rest[metric].sum()
                p = two_prop(x1, len(sub), x2, len(rest))
                rows.append({"cell": cell, "attribute": col, "value": str(val), "metric": metric,
                             "n": int(len(sub)), "rate": sub[metric].mean(), "rest_rate": rest[metric].mean(),
                             "p": p})
scan = pd.DataFrame(rows)
# Benjamini-Hochberg across every test run
scan = scan.sort_values("p").reset_index(drop=True)
m = len(scan)
scan["q"] = (scan.p * m / (scan.index + 1)).iloc[::-1].cummin().iloc[::-1].clip(upper=1)
scan["lift"] = scan.rate / scan.rest_rate.replace(0, np.nan)
sig = scan[(scan.q < FDR)].copy()
sig = sig[~((sig.attribute == "connected_data_source") & (sig.metric == "reached_first_value"))]  # definitional
sig["abs_diff"] = (sig.rate - sig.rest_rate).abs()
drivers = {}
for cell, g in sig.sort_values("abs_diff", ascending=False).groupby("cell", sort=False):
    drivers[cell] = {
        f"{x.attribute}={x.value} ({x.metric})":
        {"n": x.n, "rate": r(x.rate), "rest_of_cell_rate": r(x.rest_rate), "lift": r(x.lift, 2), "q_value": r(x.q, 4)}
        for x in g.head(8).itertuples()
    }

# ---------------------------------------------------------- 6. model checks
checks = {}

# MadKudu calibration by use case: does a low score mean low conversion everywhere?
calib = {}
for uc, g in d.groupby("primary_use_case"):
    calib[uc] = {}
    for seg in ["very good", "good", "medium", "low"]:
        sub = g[g.customer_fit_segment == seg]
        if len(sub) >= 30:
            calib[uc][seg] = {"n": int(len(sub)), "opp_rate": r(sub.opportunity_created.mean()),
                              "sdr_coverage": r(sub.in_sdr_sequence.mean())}
checks["madkudu_calibration_by_use_case"] = calib

lowfit = d[~d.high_fit]
lf_by_uc = lowfit.groupby("primary_use_case").agg(n=("user_id", "size"), opp_rate=("opportunity_created", "mean"),
                                                   first_value_rate=("activated", "mean"),
                                                   sdr_coverage=("in_sdr_sequence", "mean"))
checks["low_fit_conversion_by_use_case"] = {k: {kk: r(vv) if kk != "n" else int(vv) for kk, vv in v.items()}
                                            for k, v in lf_by_uc.to_dict("index").items()}

gov_lf = d[(~d.high_fit) & (d.primary_use_case == "AI governance")]
checks["low_fit_ai_governance"] = {
    "users": int(len(gov_lf)),
    "monthly_volume": int(round(len(gov_lf) / months)),
    "opp_rate": r(gov_lf.opportunity_created.mean()),
    "opp_rate_if_activated": r(gov_lf[gov_lf.activated].opportunity_created.mean()),
    "activated_n": int(gov_lf.activated.sum()),
    "opp_rate_if_activated_and_intent_decision_or_purchase":
        r(gov_lf[gov_lf.activated & gov_lf.intent_decision_or_purchase].opportunity_created.mean()),
    "activated_and_intent_n": int((gov_lf.activated & gov_lf.intent_decision_or_purchase).sum()),
    "sdr_coverage": r(gov_lf.in_sdr_sequence.mean()),
    "share_it_governance_role": r((gov_lf.role == "IT / Governance").mean()),
    "share_regulated_industry": r(gov_lf.industry_selfreported.isin(
        ["Financial Services", "Healthcare", "Public Sector"]).mean()),
    "high_fit_non_governance_opp_rate_for_reference":
        r(d[d.high_fit & (d.primary_use_case != "AI governance")].opportunity_created.mean()),
    "nurture_track": "Nurture - Generic",
}

# Leakage: fields that are downstream of the outcome
leak = []
for col in ["meeting_booked", "replied"]:
    p_given_opp = d.loc[d.opportunity_created, col].mean()
    leak.append({"field": col, "share_of_opps_with_field_true": r(p_given_opp),
                 "verdict": "exclude: recorded after or as part of the sales conversion, not a predictor"})
checks["leakage_excluded_fields"] = leak

# Email opens vs clicks as signals
checks["email_signal_quality"] = {
    "share_users_open_rate_ge_85pct": r(d.likely_mpp_inflated.mean()),
    "corr_open_rate_with_opp": r(d.email_open_rate.corr(d.opportunity_created.astype(float))),
    "corr_click_rate_with_opp": r(d.email_click_rate.corr(d.opportunity_created.astype(float))),
    "corr_open_rate_with_first_value": r(d.email_open_rate.corr(d.activated.astype(float))),
    "corr_click_rate_with_first_value": r(d.email_click_rate.corr(d.activated.astype(float))),
    "note": "Open rates of 85%+ are consistent with Apple Mail Privacy Protection auto-opens.",
}

# Early outreach intensity among sequenced high-fit users, practitioners vs managers
eo = {}
seq = d[d.in_sdr_sequence & d.high_fit]
for grp_name, grp in [("practitioners", seq[seq.practitioner]), ("non_practitioners", seq[~seq.practitioner])]:
    eo[grp_name] = {}
    for heavy, g in grp.groupby("heavy_early_outreach"):
        eo[grp_name]["touches_6_plus" if heavy else "touches_1_to_5"] = {
            "n": int(len(g)), "first_value_rate": r(g.activated.mean()),
            "opp_rate": r(g.opportunity_created.mean()), "unsubscribe_rate": r(g.unsubscribed.mean())}
    h, l = grp[grp.heavy_early_outreach], grp[~grp.heavy_early_outreach]
    eo[grp_name]["first_value_diff_p_value"] = r(two_prop(h.activated.sum(), len(h), l.activated.sum(), len(l)), 4)
checks["early_outreach_intensity"] = eo

# Stall point in cell B
b = d[d.cell == CELLS[(True, False)]]
checks["cell_B_stall_point"] = {
    "users": int(len(b)),
    "connected_source_but_no_first_value": int(b.stalled_after_connect.sum()),
    "share": r(b.stalled_after_connect.mean()),
    "never_connected_source": int((~b.connected_data_source).sum()),
    "stall_share_by_use_case": {k: r(v) for k, v in b.groupby("primary_use_case").stalled_after_connect.mean().items()},
    "opp_rate_stalled": r(b[b.stalled_after_connect].opportunity_created.mean()),
    "opp_rate_never_connected": r(b[~b.connected_data_source].opportunity_created.mean()),
}

# Teammate invite
checks["teammate_invite"] = {
    "invite_rate_among_activated": r(d[d.activated].invited_teammate.mean()),
    "opp_rate_activated_invited": r(d[d.activated & d.invited_teammate].opportunity_created.mean()),
    "opp_rate_activated_not_invited": r(d[d.activated & ~d.invited_teammate].opportunity_created.mean()),
}


# ------------------------------------------------------- 7. sizing grid
def n_per_arm(p1, rel_mde, alpha=0.05, power=0.8):
    p2 = min(p1 * (1 + rel_mde), 0.99)
    za, zb = norm.ppf(1 - alpha / 2), norm.ppf(power)
    pbar = (p1 + p2) / 2
    n = ((za * np.sqrt(2 * pbar * (1 - pbar)) + zb * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2) / (p2 - p1) ** 2
    return int(np.ceil(n))


def sizing(label, g, metrics):
    """Sizing for a population defined by attributes known BEFORE treatment."""
    out = {"monthly_eligible_users": int(round(len(g) / months)), "tests": {}}
    for metric, col in metrics:
        p = g[col].mean()
        if p <= 0.01 or p >= 0.95:
            continue
        for mde in [0.15, 0.25, 0.40]:
            n = n_per_arm(p, mde)
            weeks = 2 * n / max(out["monthly_eligible_users"], 1) * 4.35
            out["tests"][f"{metric} mde {int(mde * 100)}"] = {
                "baseline": r(p), "relative_mde": mde, "n_per_arm": n, "weeks_to_full_sample_50_50": r(weeks, 1)}
    return label, out


FV, OPP, INV = ("first_value_rate", "activated"), ("opp_rate", "opportunity_created"), ("teammate_invite_rate", "invited_teammate")
hf = d[d.high_fit]
sizing_grid = dict([
    sizing("All high-fit signups", hf, [FV, OPP]),
    sizing("High-fit signups who connected a data source", hf[hf.connected_data_source], [FV, OPP]),
    sizing("High-fit practitioners routed to an SDR sequence", seq[seq.practitioner], [FV, OPP]),
    sizing("Low-fit signups, AI governance use case", gov_lf, [FV, OPP]),
    sizing("Low-fit AI governance users who reached first value", gov_lf[gov_lf.activated], [OPP]),
    sizing("All users who reached first value", d[d.activated], [INV, OPP]),
    sizing("All low-fit signups", lowfit, [FV, OPP]),
])
sizing_note = ("Populations are defined by what is known before treatment, so each can be randomized. "
               "Weeks assume every eligible user enters the test, split 50/50, alpha 0.05, power 0.8.")

summary = {
    "company": "DadosPoesia (fictional). 14-day free trial, sales-led conversion only: a trial converts when Sales creates an opportunity.",
    "definitions": {
        "high_fit": f"MadKudu customer_fit_score >= {FIT_THRESHOLD} (the current SDR routing threshold)",
        "activated": "reached_first_value: completed the core action for their use case within 14 days "
                     "(ran a pipeline, published a dashboard, created a governance policy, or deployed an agent)",
        "primary_outcome": "opportunity_created",
        "secondary_outcome": "closed_won",
    },
    "data_quality": qa,
    "baseline": baseline,
    "fit_by_behavior_grid": grid,
    "significant_drivers_by_cell": drivers,
    "driver_scan_settings": {"min_subgroup_n": MIN_N, "fdr": FDR, "tests_run": int(m),
                             "method": "two-proportion z-test vs rest of cell, Benjamini-Hochberg"},
    "model_checks": checks,
    "experiment_sizing_grid": sizing_grid,
    "experiment_sizing_note": sizing_note,
}
OUT.write_text(json.dumps(summary, indent=2))
d.to_csv(OUT.parent / "unified_user_table.csv", index=False)
print(f"wrote {OUT}  ({len(json.dumps(summary)) // 1000} KB)  tests={m} significant={len(sig)}")
