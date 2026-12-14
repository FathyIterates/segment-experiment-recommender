# Trial segments and experiments: weekly recommendations

Everything below is a proposal for human review. Nothing has been launched. All rates are quoted as they appear in `summary.json`.

## 1. Headline

- **Most important finding: the fit model under-scores AI governance trials.** Low-fit AI governance users open opportunities at 0.141 [model_checks.low_fit_ai_governance.opp_rate]. Overall baseline is 0.137 [baseline.opp_rate]. Yet only 0.075 [model_checks.low_fit_ai_governance.sdr_coverage] of them get SDR coverage, and they sit on the generic nurture track. AI governance users scored "medium" convert at 0.207 [madkudu_calibration_by_use_case."AI governance".medium.opp_rate]. BI & analytics users scored "good" convert at 0.196 [madkudu_calibration_by_use_case."BI & analytics".good.opp_rate].
- **Biggest opportunity: high-fit users who stall before first value (Cell B).** This cell has 965 users [fit_by_behavior_grid."B. High fit, not activated".users], or 160 a month [fit_by_behavior_grid."B. High fit, not activated".monthly_volume]. They open opportunities at 0.085 [fit_by_behavior_grid."B. High fit, not activated".opp_rate], vs 0.484 [fit_by_behavior_grid."A. High fit, activated".opp_rate] for high-fit users who activate. Of the cell, 527 [cell_B_stall_point.connected_source_but_no_first_value] connected a data source and then stopped. A stall-point test can read in 8.8 weeks [experiment_sizing_grid."High-fit signups who connected a data source".tests."first_value_rate mde 25".weeks_to_full_sample_50_50].
- **Biggest risk: heavy early SDR outreach may be hurting practitioners. We cannot tell yet.**
  - Practitioners with 6+ early touches reach first value at 0.279 [early_outreach_intensity.practitioners.touches_6_plus.first_value_rate], vs 0.458 [early_outreach_intensity.practitioners.touches_1_to_5.first_value_rate] with fewer touches.
  - They unsubscribe at 0.048 [early_outreach_intensity.practitioners.touches_6_plus.unsubscribe_rate] vs 0.019 [early_outreach_intensity.practitioners.touches_1_to_5.unsubscribe_rate].
  - This is observational. Reps may simply send more touches to users who are already stuck.

## 2. Data health

| Item | What it limits | What I did |
|---|---|---|
| Duplicate rows in `lifecycle_engagement`: 4037 rows [data_quality.row_counts.lifecycle_engagement] vs 4000 signups [data_quality.row_counts.signups] | Engagement rates if not removed | Used the deduplicated figures that `analyze.py` already produced. |
| 6sense coverage gap: match rate 0.765 [enrichment_match_rate_6sense], 0.91 [enrichment_match_rate_6sense_business_email] for business emails | `buying_stage` (intent) findings describe matched users only. Personal-email signups are mostly missing. | Used intent only as a supporting signal, never as the sole targeting rule. Asked for unmatched-user conversion (Section 6). |
| `role = 'Other'` for a share of users | Role-based targeting misses some users | Used role only alongside use case. Asked for a cleanup plan (Section 6). |
| Leakage: `meeting_booked` and `replied` are part of the sales conversion itself | Would fake a "driver" | Excluded from all evidence and all targeting. |
| Inflated email opens: 0.413 [email_signal_quality.share_users_open_rate_ge_85pct] of users show 85%+ open rates, consistent with Apple auto-opens. Opens correlate 0.054 [email_signal_quality.corr_open_rate_with_opp] with opportunity; clicks correlate 0.197 [email_signal_quality.corr_click_rate_with_opp]. | Open rate is not a usable metric | Used click rates only. Open rate appears in no metric and no segment rule. |
| `in_sdr_sequence=True` looks like a Cell A driver: 0.514 [significant_drivers_by_cell."A. High fit, activated"."in_sdr_sequence=True (opportunity_created)".rate] vs 0.3 [significant_drivers_by_cell."A. High fit, activated"."in_sdr_sequence=True (opportunity_created)".rest_of_cell_rate] | Routing follows fit score, so this mixes SDR effect with who gets routed | Not used as evidence that SDR outreach works. |
| Driver scan allows subgroups as small as 40 [driver_scan_settings.min_subgroup_n] across 324 tests [driver_scan_settings.tests_run] | Subgroups under 100 users are noisy | Marked every finding under 100 users as **directional**. |
| No significant drivers are reported for Cell D | Little guidance on what moves Cell D | Gave Cell D Low confidence. Asked whether the scan ran on D. |
| Data runs to 2026-11-30 | Late signups may not have closed yet, so `won_rate` may be understated | Used `opp_rate` as the conversion outcome. Asked about the opportunity-to-close lag. |

## 3. Segment cards

### A. High fit, activated: "PQL handoff"

- **Size:** 643 users [fit_by_behavior_grid."A. High fit, activated".users], 107 a month [fit_by_behavior_grid."A. High fit, activated".monthly_volume].
- **Outcomes:**
  - Opportunity rate 0.484 [fit_by_behavior_grid."A. High fit, activated".opp_rate].
  - Won rate 0.24 [fit_by_behavior_grid."A. High fit, activated".won_rate].
  - Average won ACV $31350 [fit_by_behavior_grid."A. High fit, activated".avg_acv_won_usd].
  - Teammate invite rate 0.435 [fit_by_behavior_grid."A. High fit, activated".teammate_invite_rate].
  - Email click rate 0.132 [fit_by_behavior_grid."A. High fit, activated".email_click_rate].
- **What is different:**
  - Invited a teammate: 0.621 [significant_drivers_by_cell."A. High fit, activated"."invited_teammate=True (opportunity_created)".rate] vs 0.377 [significant_drivers_by_cell."A. High fit, activated"."invited_teammate=True (opportunity_created)".rest_of_cell_rate], n 280 [significant_drivers_by_cell."A. High fit, activated"."invited_teammate=True (opportunity_created)".n].
  - Self-reported 5000+ employees: 0.585 [significant_drivers_by_cell."A. High fit, activated"."company_size_selfreported=5000+ (opportunity_created)".rate] vs 0.447 [significant_drivers_by_cell."A. High fit, activated"."company_size_selfreported=5000+ (opportunity_created)".rest_of_cell_rate], n 171 [significant_drivers_by_cell."A. High fit, activated"."company_size_selfreported=5000+ (opportunity_created)".n].
  - Intent stage Decision: 0.611 [significant_drivers_by_cell."A. High fit, activated"."buying_stage=Decision (opportunity_created)".rate], n 126 [significant_drivers_by_cell."A. High fit, activated"."buying_stage=Decision (opportunity_created)".n]. This covers 6sense-matched users only.
  - *Directional:* AI governance converts at 0.75 [significant_drivers_by_cell."A. High fit, activated"."primary_use_case=AI governance (opportunity_created)".rate], n 60 [significant_drivers_by_cell."A. High fit, activated"."primary_use_case=AI governance (opportunity_created)".n].
  - *Directional:* 51-200 employees converts at 0.247 [significant_drivers_by_cell."A. High fit, activated"."company_size_selfreported=51-200 (opportunity_created)".rate], n 81 [significant_drivers_by_cell."A. High fit, activated"."company_size_selfreported=51-200 (opportunity_created)".n].
- **Play:** PQL handoff. Sales gets a brief within 24 hours of first value. Lifecycle shifts to expansion content such as inviting teammates.
- **Confidence: High.** This is a large cell with clear outcome separation. The play is already standard.

### B. High fit, not activated: "Assisted onboarding"

- **Size:** 965 users [fit_by_behavior_grid."B. High fit, not activated".users], 160 a month [fit_by_behavior_grid."B. High fit, not activated".monthly_volume].
- **Outcomes:**
  - Opportunity rate 0.085 [fit_by_behavior_grid."B. High fit, not activated".opp_rate].
  - Won rate 0.037 [fit_by_behavior_grid."B. High fit, not activated".won_rate].
  - Average won ACV $29175 [fit_by_behavior_grid."B. High fit, not activated".avg_acv_won_usd].
  - Median active days 5 [fit_by_behavior_grid."B. High fit, not activated".median_active_days].
- **What is different:**
  - Stall after connecting a source: 0.546 [fit_by_behavior_grid."B. High fit, not activated".stalled_after_connect_rate].
  - Heavy early outreach rate 0.372 [fit_by_behavior_grid."B. High fit, not activated".heavy_early_outreach_rate], vs 0.249 [fit_by_behavior_grid."A. High fit, activated".heavy_early_outreach_rate] in Cell A.
  - Email click rate 0.068 [fit_by_behavior_grid."B. High fit, not activated".email_click_rate].
  - *Directional:* AI governance converts at 0.266 [significant_drivers_by_cell."B. High fit, not activated"."primary_use_case=AI governance (opportunity_created)".rate], n 64 [significant_drivers_by_cell."B. High fit, not activated"."primary_use_case=AI governance (opportunity_created)".n].
  - *Directional:* intent stage Purchase converts at 0.241 [significant_drivers_by_cell."B. High fit, not activated"."buying_stage=Purchase (opportunity_created)".rate], n 83 [significant_drivers_by_cell."B. High fit, not activated"."buying_stage=Purchase (opportunity_created)".n].
- **Play:** Assisted onboarding at the stall point. Sales outreach supports onboarding, not the pitch.
- **Confidence: Medium.** The size and the stall pattern are solid. Both drivers are directional, and the outreach link may be reverse causation.

### C. Low fit, activated: "Self-serve plus"

- **Size:** 887 users [fit_by_behavior_grid."C. Low fit, activated".users], 147 a month [fit_by_behavior_grid."C. Low fit, activated".monthly_volume].
- **Outcomes:**
  - Opportunity rate 0.162 [fit_by_behavior_grid."C. Low fit, activated".opp_rate]. This is above baseline of 0.137 [baseline.opp_rate].
  - Won rate 0.071 [fit_by_behavior_grid."C. Low fit, activated".won_rate].
  - Average won ACV $24968 [fit_by_behavior_grid."C. Low fit, activated".avg_acv_won_usd].
  - SDR coverage only 0.07 [fit_by_behavior_grid."C. Low fit, activated".sdr_coverage].
- **What is different:**
  - Business email: 0.195 [significant_drivers_by_cell."C. Low fit, activated"."email_type=business (opportunity_created)".rate], n 698 [significant_drivers_by_cell."C. Low fit, activated"."email_type=business (opportunity_created)".n]. Personal email: 0.042 [significant_drivers_by_cell."C. Low fit, activated"."email_type=personal (opportunity_created)".rate], n 189 [significant_drivers_by_cell."C. Low fit, activated"."email_type=personal (opportunity_created)".n].
  - AI governance: 0.297 [significant_drivers_by_cell."C. Low fit, activated"."primary_use_case=AI governance (opportunity_created)".rate] vs 0.118 [significant_drivers_by_cell."C. Low fit, activated"."primary_use_case=AI governance (opportunity_created)".rest_of_cell_rate], n 219 [significant_drivers_by_cell."C. Low fit, activated"."primary_use_case=AI governance (opportunity_created)".n].
  - IT / Governance role: 0.304 [significant_drivers_by_cell."C. Low fit, activated"."role=IT / Governance (opportunity_created)".rate], n 171 [significant_drivers_by_cell."C. Low fit, activated"."role=IT / Governance (opportunity_created)".n].
  - Invited a teammate: 0.25 [significant_drivers_by_cell."C. Low fit, activated"."invited_teammate=True (opportunity_created)".rate] vs 0.105 [significant_drivers_by_cell."C. Low fit, activated"."invited_teammate=True (opportunity_created)".rest_of_cell_rate], n 352 [significant_drivers_by_cell."C. Low fit, activated"."invited_teammate=True (opportunity_created)".n].
  - Intent stage Decision: 0.302 [significant_drivers_by_cell."C. Low fit, activated"."buying_stage=Decision (opportunity_created)".rate], n 106 [significant_drivers_by_cell."C. Low fit, activated"."buying_stage=Decision (opportunity_created)".n]. This covers matched users only.
  - 1-50 employees: lower, at 0.12 [significant_drivers_by_cell."C. Low fit, activated"."company_size_selfreported=1-50 (opportunity_created)".rate], n 417 [significant_drivers_by_cell."C. Low fit, activated"."company_size_selfreported=1-50 (opportunity_created)".n].
  - *Directional:* 1001-5000 employees converts at 0.381 [significant_drivers_by_cell."C. Low fit, activated"."company_size_selfreported=1001-5000 (opportunity_created)".rate], n 42 [significant_drivers_by_cell."C. Low fit, activated"."company_size_selfreported=1001-5000 (opportunity_created)".n].
- **Play:** Self-serve plus. Review the fit model for AI governance and IT / Governance users before writing them off. Any routing change is a human decision (Section 5). Everyone else stays on product-led nurture.
- **Confidence: Medium.** The drivers are strong and large. Whether sales attention would add opportunities cannot be tested in a reasonable time (see Experiment 4 note).

### D. Low fit, not activated: "Automated nurture"

- **Size:** 1505 users [fit_by_behavior_grid."D. Low fit, not activated".users], 250 a month [fit_by_behavior_grid."D. Low fit, not activated".monthly_volume].
- **Outcomes:**
  - Opportunity rate 0.008 [fit_by_behavior_grid."D. Low fit, not activated".opp_rate].
  - Won rate 0.002 [fit_by_behavior_grid."D. Low fit, not activated".won_rate].
  - Stall after connecting a source: 0.521 [fit_by_behavior_grid."D. Low fit, not activated".stalled_after_connect_rate].
  - Email click rate 0.057 [fit_by_behavior_grid."D. Low fit, not activated".email_click_rate].
- **What is different:** No significant drivers are reported for this cell.
- **Play:** Automated nurture aimed at first value. No SDR time. Measure activation, not conversion.
- **Confidence:** High that SDR time is not warranted. Low on which nurture content will work.

### Sub-segment 1: Low-fit, AI governance use case (spans C and D)

- **Size:** 496 users [model_checks.low_fit_ai_governance.users], 82 a month [model_checks.low_fit_ai_governance.monthly_volume].
- **Outcomes:**
  - Opportunity rate 0.141 [model_checks.low_fit_ai_governance.opp_rate]. For reference, high-fit non-governance users convert at 0.223 [model_checks.low_fit_ai_governance.high_fit_non_governance_opp_rate_for_reference].
  - Low-fit opportunity rates for other use cases: AI agent builder 0.041 [low_fit_conversion_by_use_case."AI agent builder".opp_rate], BI & analytics 0.051 [low_fit_conversion_by_use_case."BI & analytics".opp_rate], ETL pipelines 0.043 [low_fit_conversion_by_use_case."ETL pipelines".opp_rate].
- **What is different:**
  - Activated users convert at 0.297 [model_checks.low_fit_ai_governance.opp_rate_if_activated], n 219 [model_checks.low_fit_ai_governance.activated_n].
  - *Directional:* activated users with Decision or Purchase intent convert at 0.46 [model_checks.low_fit_ai_governance.opp_rate_if_activated_and_intent_decision_or_purchase], n 50 [model_checks.low_fit_ai_governance.activated_and_intent_n].
  - Composition: IT / Governance role share 0.653 [model_checks.low_fit_ai_governance.share_it_governance_role]; regulated industry share 0.603 [model_checks.low_fit_ai_governance.share_regulated_industry].
  - Nurture today: "Nurture - Generic".
  - Calibration: AI governance scored "medium" converts at 0.207 [madkudu_calibration_by_use_case."AI governance".medium.opp_rate], n 135 [madkudu_calibration_by_use_case."AI governance".medium.n]. ETL pipelines scored "good" converts at 0.161 [madkudu_calibration_by_use_case."ETL pipelines".good.opp_rate].
- **Play:**
  - Self-serve plus, with a governance-specific nurture track (Experiment 4).
  - A RevOps review of how MadKudu scores this use case.
  - Whether to route activated users with business email to sales is a decision for the sales leader.
- **Confidence: Medium-High.** The sizes are large and the C driver is significant. Caveat: "first value" for governance may be an easier action than for other use cases. The confounder to rule out is regulated industry and role mix.

### Sub-segment 2: Cell B users who connected a source but did not reach first value

- **Size:** 527 [cell_B_stall_point.connected_source_but_no_first_value] of 965 [cell_B_stall_point.users]. Another 438 [cell_B_stall_point.never_connected_source] never connected a source. Monthly volume is not in the file (see Section 6).
- **Outcomes:** Opportunity rate 0.097 [cell_B_stall_point.opp_rate_stalled] for stalled users vs 0.071 [cell_B_stall_point.opp_rate_never_connected] for never-connected users.
- **Stall share by use case:**
  - ETL pipelines 0.579 [cell_B_stall_point.stall_share_by_use_case."ETL pipelines"]
  - AI governance 0.578 [cell_B_stall_point.stall_share_by_use_case."AI governance"]
  - BI & analytics 0.522 [cell_B_stall_point.stall_share_by_use_case."BI & analytics"]
  - AI agent builder 0.494 [cell_B_stall_point.stall_share_by_use_case."AI agent builder"]
- **Play:** Assisted onboarding triggered when a source is connected: use-case template, in-app checklist, and an optional setup call.
- **Confidence: Medium.** The stall point is clear. That help at the stall point moves first value is a hypothesis, not a finding.

## 4. Experiment backlog

**Ranking logic:** The order follows Impact, then Confidence, then Effort. Ties go to tests that need no sales sign-off and read sooner. That puts the two cheap, reversible lifecycle tests first.

### 1. Teammate-invite prompt after first value

- **Hypothesis:** If we prompt all activated users to invite teammates (in-app plus one email), teammate_invite_rate rises. The evidence: activated users who invited open opportunities at 0.415 [model_checks.teammate_invite.opp_rate_activated_invited] vs 0.215 [model_checks.teammate_invite.opp_rate_activated_not_invited].
- **Population:** All users who reached first value. 254 a month [experiment_sizing_grid."All users who reached first value".monthly_eligible_users]. Randomize at the first-value event.
- **Treatment:** Invite prompt plus expansion email.
- **Control:** Current experience.
- **Primary metric:** teammate_invite_rate.
- **Guardrails:** opp_rate, unsubscribe_rate, email click rate.
- **Sizing:** "All users who reached first value", teammate_invite_rate:
  - Default: baseline 0.413 [experiment_sizing_grid."All users who reached first value".tests."teammate_invite_rate mde 25".baseline], relative MDE 0.25 [experiment_sizing_grid."All users who reached first value".tests."teammate_invite_rate mde 25".relative_mde], 365 per arm [experiment_sizing_grid."All users who reached first value".tests."teammate_invite_rate mde 25".n_per_arm], 12.5 weeks [experiment_sizing_grid."All users who reached first value".tests."teammate_invite_rate mde 25".weeks_to_full_sample_50_50].
  - Faster read if we expect a large effect: relative MDE 0.4 [experiment_sizing_grid."All users who reached first value".tests."teammate_invite_rate mde 40".relative_mde], 143 per arm [experiment_sizing_grid."All users who reached first value".tests."teammate_invite_rate mde 40".n_per_arm], 4.9 weeks [experiment_sizing_grid."All users who reached first value".tests."teammate_invite_rate mde 40".weeks_to_full_sample_50_50].
- **Likely confounder:** Invites may mark a buying team that already exists. If so, more prompted invites could raise invites without raising opportunities. That is why opp_rate is a guardrail.
- **Ratings:** Impact High. Confidence Medium (significant drivers in A and C with n over 100, but the mechanism is unproven). Effort Low.

### 2. Stall-point assisted onboarding for high-fit users who connect a source

- **Hypothesis:** If high-fit users get use-case templates, an in-app checklist and a setup-call offer right after connecting a source, first_value_rate rises. The evidence: 0.546 [cell_B_stall_point.share] of Cell B stalled at exactly this point.
- **Population:** High-fit signups who connected a data source. 194 a month [experiment_sizing_grid."High-fit signups who connected a data source".monthly_eligible_users]. Randomize at the connect event, which comes before treatment.
- **Treatment:** Stall-point help package.
- **Control:** Current onboarding.
- **Primary metric:** first_value_rate.
- **Guardrails:** opp_rate, unsubscribe_rate, SDR/SE hours if setup calls use them.
- **Sizing:** Baseline 0.55 [experiment_sizing_grid."High-fit signups who connected a data source".tests."first_value_rate mde 25".baseline], relative MDE 0.25 [experiment_sizing_grid."High-fit signups who connected a data source".tests."first_value_rate mde 25".relative_mde], 196 per arm [experiment_sizing_grid."High-fit signups who connected a data source".tests."first_value_rate mde 25".n_per_arm], 8.8 weeks [experiment_sizing_grid."High-fit signups who connected a data source".tests."first_value_rate mde 25".weeks_to_full_sample_50_50].
- **Likely confounder:** SDR cadence differs by rep and runs in parallel. Stratify randomization by assigned rep. Use-case mix also varies, so stratify by use case too.
- **Ratings:** Impact High. Confidence Medium. Effort Medium (the checklist may need product work).

### 3. Cap early SDR touches for high-fit practitioners

- **Hypothesis:** If early SDR touches for high-fit practitioners stay within the `touches_1_to_5` band, first_value_rate rises and unsubscribes fall.
  - Evidence: practitioners with 6+ touches reach first value at 0.279 [early_outreach_intensity.practitioners.touches_6_plus.first_value_rate] vs 0.458 [early_outreach_intensity.practitioners.touches_1_to_5.first_value_rate] (p 0.0 [early_outreach_intensity.practitioners.first_value_diff_p_value]).
  - For non-practitioners the gap is not significant (p 0.1251 [early_outreach_intensity.non_practitioners.first_value_diff_p_value]).
- **Population:** High-fit practitioners routed to an SDR sequence. 135 a month [experiment_sizing_grid."High-fit practitioners routed to an SDR sequence".monthly_eligible_users]. Randomize at routing.
- **Treatment:** Capped cadence, with content focused on onboarding.
- **Control:** Current cadence.
- **Primary metric:** first_value_rate.
- **Guardrails:** opp_rate, unsubscribe_rate, SDR hours.
- **Sizing:**
  - Default: baseline 0.393 [experiment_sizing_grid."High-fit practitioners routed to an SDR sequence".tests."first_value_rate mde 40".baseline], relative MDE 0.4 [experiment_sizing_grid."High-fit practitioners routed to an SDR sequence".tests."first_value_rate mde 40".relative_mde], 157 per arm [experiment_sizing_grid."High-fit practitioners routed to an SDR sequence".tests."first_value_rate mde 40".n_per_arm], 10.1 weeks [experiment_sizing_grid."High-fit practitioners routed to an SDR sequence".tests."first_value_rate mde 40".weeks_to_full_sample_50_50]. This only detects a large effect.
  - A 0.25 MDE takes 25.8 weeks [experiment_sizing_grid."High-fit practitioners routed to an SDR sequence".tests."first_value_rate mde 25".weeks_to_full_sample_50_50].
- **Likely confounder:** Reverse causation. Reps may add touches to users who are already stuck.
- **Ratings:** Impact High. Confidence Medium. Effort Medium (changes an existing sales cadence).
- **Needs:** Sales leader sign-off and a written rollback plan.

### 4. Governance-specific nurture for low-fit AI governance signups

- **Hypothesis:** If low-fit AI governance signups move from "Nurture - Generic" to a governance track (policy templates, regulated-industry examples), first_value_rate rises. The evidence: activated users in this group convert at 0.297 [model_checks.low_fit_ai_governance.opp_rate_if_activated], and the audience is mostly IT / Governance roles (0.653 [model_checks.low_fit_ai_governance.share_it_governance_role]).
- **Population:** Low-fit signups with the AI governance use case. 82 a month [experiment_sizing_grid."Low-fit signups, AI governance use case".monthly_eligible_users]. Randomize at signup.
- **Treatment:** Governance nurture track.
- **Control:** Generic nurture.
- **Primary metric:** first_value_rate.
- **Guardrails:** unsubscribe_rate, opp_rate.
- **Sizing:**
  - Default: baseline 0.442 [experiment_sizing_grid."Low-fit signups, AI governance use case".tests."first_value_rate mde 40".baseline], relative MDE 0.4 [experiment_sizing_grid."Low-fit signups, AI governance use case".tests."first_value_rate mde 40".relative_mde], 125 per arm [experiment_sizing_grid."Low-fit signups, AI governance use case".tests."first_value_rate mde 40".n_per_arm], 13.3 weeks [experiment_sizing_grid."Low-fit signups, AI governance use case".tests."first_value_rate mde 40".weeks_to_full_sample_50_50]. This is slow and detects only large effects.
- **Likely confounder:** Regulated-industry mix, and any routing change for this group made during the test. Freeze routing for this population while it runs.
- **Ratings:** Impact High (the segment converts above baseline). Confidence Medium. Effort Medium (new content).
- **Note on routing:** A sales-routing test for *activated* users in this group is not feasible. Even at a 0.4 MDE it needs 61.6 weeks [experiment_sizing_grid."Low-fit AI governance users who reached first value".tests."opp_rate mde 40".weeks_to_full_sample_50_50]. That question goes to people (Section 5).

### 5. Activation nurture for low-fit signups

- **Hypothesis:** If low-fit signups get use-case-specific stall-point help by email and in-app, with no SDR involvement, first_value_rate rises. The evidence is weak: Cell D stalls after connecting a source at 0.521 [fit_by_behavior_grid."D. Low fit, not activated".stalled_after_connect_rate], and clicks correlate 0.398 [email_signal_quality.corr_click_rate_with_first_value] with first value.
- **Population:** All low-fit signups. 397 a month [experiment_sizing_grid."All low-fit signups".monthly_eligible_users].
- **Treatment:** Activation nurture.
- **Control:** Current nurture.
- **Primary metric:** first_value_rate.
- **Guardrails:** unsubscribe_rate, opp_rate.
- **Sizing:** Baseline 0.371 [experiment_sizing_grid."All low-fit signups".tests."first_value_rate mde 25".baseline], relative MDE 0.25 [experiment_sizing_grid."All low-fit signups".tests."first_value_rate mde 25".relative_mde], 443 per arm [experiment_sizing_grid."All low-fit signups".tests."first_value_rate mde 25".n_per_arm], 9.7 weeks [experiment_sizing_grid."All low-fit signups".tests."first_value_rate mde 25".weeks_to_full_sample_50_50].
- **Overlap:** This population includes Experiment 4's users. Either run it after Experiment 4, or add a sizing row that excludes AI governance.
- **Likely confounder:** Personal-email signups, who carry low intent and are poorly enriched.
- **Ratings:** Impact High. Confidence Low (no drivers reported for D). Effort Low.

## 5. Decisions for a person

1. **Routing for low-fit AI governance users.** Should activated users with business email be routed to sales, or should MadKudu be recalibrated for this use case?
   - This changes SDR workload and cannot be A/B tested on opportunities in a reasonable time.
   - Decision owners: **Sales leader and RevOps.**
2. **SDR touch cap (Experiment 3).** Needs sign-off, a rollback plan, and an SDR-hours guardrail. Owner: **Sales leader.**
3. **Who runs setup calls in Experiment 2.** If SDRs or SEs run them, this is a workload change. Owner: **Sales leader**, otherwise the **Lifecycle lead.**
4. **Overlap rules.** Experiments 1, 2 and 3 share users, and Experiments 4 and 5 share users. Choose between independent randomization with stratification and running tests in sequence. Owner: **RevOps / analyst.**
5. **PQL brief SLA for Cell A.** The 24-hour brief commits sales time. Owner: **Sales leader.**
6. **Governance content (Experiment 4).** Messaging aimed at regulated industries may need **brand or legal** review.
7. **Approval of the write-back attributes below.** Owner: **RevOps.**

## 6. Questions for the reviewer

1. Which roles count as "practitioners"? This is needed for Experiment 3 and for write-back.
2. What are the field names for "connected a data source" and the early SDR touch count? They are needed for write-back.
3. What is the monthly volume of Cell B users who stall after connecting a source?
4. Please add a sizing row for low-fit signups *excluding* AI governance, so Experiment 5 can run alongside Experiment 4.
5. Please add a sizing row with a leading metric, such as teammate_invite_rate, for low-fit AI governance users who reached first value.
6. Is SDR-hours data available for guardrails?
7. What are unsubscribe-rate baselines per test population?
8. What is the conversion rate for users with no 6sense match?
9. Did the driver scan run on Cell D and find nothing, or was it skipped?
10. What is the typical lag from opportunity to close? This tells us whether `won_rate` is complete for autumn signups.
11. Is SDR routing purely threshold-based? If not, what else affects `in_sdr_sequence`?
12. Is the governance "first value" action (create a policy) comparable in difficulty to the actions for other use cases?
13. Is there a plan to reduce `role = 'Other'`?

## 7. Proposed write-back

The threshold value `60` comes from the text of `definitions.high_fit` (the current SDR routing threshold).

```json
{
  "status": "pending_approval",
  "excluded_fields": ["meeting_booked", "replied", "email_open_rate"],
  "attributes": [
    {
      "name": "dp_trial_cell",
      "status": "pending_approval",
      "threshold_source": "definitions.high_fit",
      "rules": [
        {"value": "A_high_fit_activated", "when": {"customer_fit_score": {">=": 60}, "reached_first_value": true}, "play": "PQL handoff"},
        {"value": "B_high_fit_not_activated", "when": {"customer_fit_score": {">=": 60}, "reached_first_value": false}, "play": "Assisted onboarding"},
        {"value": "C_low_fit_activated", "when": {"customer_fit_score": {"<": 60}, "reached_first_value": true}, "play": "Self-serve plus"},
        {"value": "D_low_fit_not_activated", "when": {"customer_fit_score": {"<": 60}, "reached_first_value": false}, "play": "Automated nurture"}
      ]
    },
    {
      "name": "dp_lowfit_ai_governance",
      "status": "pending_approval",
      "when": {"customer_fit_score": {"<": 60}, "primary_use_case": "AI governance"},
      "use": "Nurture track assignment for Experiment 4 only. No routing change."
    },
    {
      "name": "dp_lowfit_governance_sales_review_candidate",
      "status": "pending_approval",
      "when": {"customer_fit_score": {"<": 60}, "primary_use_case": "AI governance", "reached_first_value": true, "email_type": "business"},
      "use": "Flag for RevOps and sales review. Not routed until the sales leader decides."
    },
    {
      "name": "dp_teammate_invited",
      "status": "pending_approval",
      "when": {"invited_teammate": true},
      "use": "Include in the Cell A PQL brief and in expansion content."
    }
  ],
  "pending_field_confirmation": ["connected_source flag for the Cell B stall sub-segment", "practitioner role list"]
}
```