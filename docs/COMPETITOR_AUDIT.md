# ScopeGuard — Competitor Feature Audit

*Verified via web research (Nov 2026) to close the unverified claim noted in Section 7 of the proposal.*

## Summary Finding

The claim in Section 7 holds: **none of Bonsai, HoneyBook, Moxie, or Dubsado automatically compares incoming client messages against a structured scope ledger, flags out-of-scope requests with verbatim clause citations, or drafts priced change orders.**

All four suites handle scope *before* work starts (proposals/SOWs) and *after* hours are already spent (manual time-tracking vs. budget alerts and manual supplemental invoices). **HoneyBook AI** adds generic email drafting and thread summaries, but does not ground replies in a structured contract ledger or verify clause citations.

## Feature Comparison Matrix

| Capability | Hello Bonsai | HoneyBook | Moxie | Dubsado | **ScopeGuard** |
|---|---|---|---|---|---|
| Upfront contract / SOW templates | Yes | Yes (Smart Files) | Yes | Yes (custom forms) | Import existing PDF/text |
| Structured **confirmed scope ledger** | No | No | No | No | **Yes** |
| **Continuous message checking** against contract | No | No | No | No | **Yes (Gmail + paste)** |
| **AI scope-creep classification** (`in_scope` / `ambiguous` / `out_of_scope`) | No | No | No | No | **Yes** |
| **Verified verbatim clause citation** guardrail | No | No | No | No | **Yes** |
| **History-grounded effort & price estimate** | Manual time vs. budget | Financial Insights (pricing benchmarks) | Manual task/time tracking | Native time tracking | **Yes (pgvector past tasks)** |
| **Auto-drafted reply + priced change order** | Manual supplemental invoice | HoneyBook AI drafts generic emails; manual add-on | Manual quote/invoice | Manual custom form/invoice | **Yes (tone-controlled, human-approved)** |

## Positioning Takeaway

ScopeGuard does not compete head-on with full freelance suites (invoicing, bookkeeping, scheduling). It sits as a lightweight **scope-protection layer** between the signed brief and client email/chat—catching unpaid work *before* the freelancer starts doing it.
