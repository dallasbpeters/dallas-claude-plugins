---
name: freelance
description: How Dallas prices and scopes freelance work for dallaspeters.com clients. Use when drafting a proposal, a quote, packages, add-ons, an agreement, or an invoice, or when Dallas asks "what should I charge", "price this", "scope this", or "write the proposal".
user-invocable: true
argument-hint: "[client or project]"
---

# Freelance pricing and scope

Dallas sells design work under dallaspeters.com. Proposals, agreements, and invoices are built in the admin of `~/Development/addison-photos` (the `dallas-images` site): a proposal at `/proposal/<slug>`, then an agreement and a Stripe invoice from it.

Read `~/.almanac-desk/assistant/system/freelance_pricing.md` before you suggest any price. It is private (past proposals and prices), so it lives outside this public plugin.

## Drafting a proposal

1. Restate what the client asked for in two short paragraphs (the `summary`). Name the pieces of work hidden in the ask, then build the options up in that order.
2. Offer three packages that build on each other: a small fixed first step, the recommended package, and an ongoing option. Mark one `recommended`.
3. For each package, fill every field: who it is best for (one sentence), what it includes (one line per deliverable), price, price note (`fixed`, `3-month minimum`), payment, revisions, timeline.
4. Add add-ons for the work clients usually ask for next. Price them as `+$` amounts or a percentage.
5. Keep the default sections, process, and terms from `config/proposal.ts` (`DEFAULT_PROPOSAL_DOC`) unless Dallas changes them. They are written to be true for any client.
6. Set `validUntil` about three weeks out.

## Rules

- Use only prices from the reference or from Dallas in this session. Never invent a rate. If the reference has no fit, ask Dallas.
- Put price against scope, never against hours, unless Dallas asks for hourly.
- Freelance work is personal. Keep it out of RoleModel drafts (#checkin, 15Five, High Fives).
- Never send a proposal, agreement, or invoice. Draft it, and Dallas sends it.
- After a proposal is accepted or declined, add a row to the past work table in the reference.
