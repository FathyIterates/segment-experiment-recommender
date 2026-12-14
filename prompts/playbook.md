# Playbook: fit x behavior plays and experiment rules

This file holds the team's judgment. The agent picks from it; people edit it.

## The grid

Fit = MadKudu customer fit score at or above the routing threshold.
Behavior = reached first value (the core action for the user's use case) within the 14-day trial.

| | Reached first value | Did not reach first value |
|---|---|---|
| **High fit** | **A. PQL handoff.** Sales gets a brief within 24 hours of first value: use case, what they built, who else is on the account, intent stage. Lifecycle shifts to expansion content (invite teammates, connect a second source). | **B. Assisted onboarding.** The problem is product progress, not awareness. Lead with help at the stall point (setup call, templates, in-app checklist). Sales outreach supports onboarding, not the pitch. |
| **Low fit** | **C. Self-serve plus.** Value is proven, fit is unclear. Check whether the fit model is wrong for this group before writing them off. Route sub-groups with strong evidence to sales; keep the rest on product-led nurture. | **D. Automated nurture.** No SDR time. Low-cost lifecycle aimed at first value. Measure the activation rate, not conversion. |

## Experiment rules

1. One primary metric per test. Use the earliest metric that predicts conversion (first value, teammate invite) when the conversion metric would take more than 12 weeks to read.
2. Every test names guardrails: unsubscribe rate, opportunity rate, and SDR hours where relevant.
3. Randomize on what is known before treatment. Never define a test population by an outcome.
4. A test that changes sales routing or SDR cadence needs the sales leader's sign-off and a written rollback plan.
5. Prefer reversible tests. Prefer tests a team of three can build in two weeks or less.
6. Rating guide:
   - Impact: High if it touches more than 150 users a month or a segment converting above baseline.
   - Confidence: High if backed by a significant driver with n of 100 or more and a plausible mechanism.
   - Effort: Low if it uses existing tools and content; High if it needs engineering or a new sales process.
