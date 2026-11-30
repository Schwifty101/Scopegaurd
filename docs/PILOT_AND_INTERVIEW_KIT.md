# ScopeGuard — Customer Interview & 1-Week Pilot Kit

Use this kit to collect primary validation evidence for Section 3 and Section 8 of the final report (10 interviews, 1-week pilot with 5–8 freelancers, and 6-freelancer blinded draft rating).

---

## 1. 10-Freelancer Discovery Interview Script (10–15 min)

Record answers in a simple CSV/Sheet (`name_or_id, role, pricing_model, hourly_rate, unpaid_hrs_per_week, pushback_friction, wtp_usd_per_month, top_quote`).

1. What kind of freelance work do you do, and roughly what share is fixed-price vs. hourly?
2. Tell me about the last time a client asked for "one small extra thing" outside what you agreed. What happened?
3. Roughly how many unpaid hours do you do in a typical week because of extra revisions or unbilled requests?
4. Where do those extra requests usually arrive (Gmail, WhatsApp, Upwork, Slack, calls)?
5. Why did you say yes (or hesitate to push back) — rating risk, awkwardness, or not worth writing a new quote?
6. When you *do* push back, how long does it take you to check the original brief and write a polite reply?
7. *(Show 2-minute ScopeGuard demo)* Would you trust a flag if it quotes the exact clause from your signed brief?
8. What would make you *stop* using it (e.g., false alarms, tone sounding robotic, privacy)?
9. If it caught even 1 unpaid hour a month, would you pay **\$9/month**? What price feels fair?
10. Would you try it on one active client project for 7 days starting this week?

---

## 2. One-Week Pilot Protocol (5–8 Freelancers)

1. **Day 0 (5 min onboarding):** Freelancer uploads 1 active contract/brief, confirms the Scope Ledger, sets their hourly rate, and logs 3–5 past tasks.
2. **Days 1–6 (daily use):** Freelancer pastes every new client request (or syncs Gmail) into ScopeGuard before replying. They click **Dismiss false alarm** on any wrong flag.
3. **Day 7 (exit check):**
   - Export metrics from `GET /analytics`: `total_checked`, `out_of_scope_count`, `ambiguous_count`, `dismissed_count`, `hours_caught`, `revenue_recovered`, `llm_total_cost_usd`.
   - Ask 3 exit questions: *(a) Did you send any ScopeGuard draft or change order? (b) How much money/hours did it save or clarify? (c) Willingness to pay (\$0 / \$5 / \$9 / \$15+)?*

---

## 3. Blinded Draft Quality Rating Sheet (6 Freelancers)

For 10 `out_of_scope` / `ambiguous` test messages, show each rater two unlabeled drafts in randomized A/B order:
- **Draft A/B:** ScopeGuard (clause-grounded + effort/price + change order) vs. Plain LLM (no ledger, no effort history).
- Rate each 1–5 on **Politeness**, **Clarity/Accuracy**, and **Ready-to-Send**, plus **Which would you actually send? (A or B)**.
- Target from proposal: **mean ≥ 4.0 / 5.0** and **ScopeGuard preferred in ≥ 60% of pairs**.
