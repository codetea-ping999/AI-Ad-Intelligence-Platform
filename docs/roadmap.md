# Implementation roadmap

## Phase 0 — Prototype (this change)

- [x] Repository scaffolding and CI
- [x] First DB migration and demo seed
- [x] Contextual weighted ad selection, no-fill and eligibility checks
- [x] Signed event tracking, click redirects, idempotent metrics
- [x] Browser demo SDK
- [x] Requirements, architecture, OpenAPI and security notes
- [ ] PostgreSQL integration in an actual Docker runtime (local environment lacks Docker)
- [ ] Live cross-browser SDK check

## Phase 1 — Human-approved AI ad operations

1. OIDC login and organization-aware advertiser/publisher CRUD, audited role assignments.
2. Draft/approve/pause lifecycle for creatives and campaigns; publication policy checks.
3. Creative Agent: provider abstraction and brand-aware headline/body variants. Never auto-publish.
4. Analysis Agent: aggregate performance, sample sizes, uncertainty and explicit evidence links.
5. Approval Gate: immutable recommendation, proposed diff, one-click approval/rejection and execution idempotency.
6. Randomized A/B experiments with registered primary outcome and transparent reports.
7. Observability, API rate limiting, domain verification, retention controls and abuse moderation.

## Phase 2 — Platform integrations

- Read-only Google Ads/Meta Ads connectors using official APIs and explicitly authorized scopes.
- Align differences in conversion windows, attribution models, currencies and time zones before cross-platform comparisons.
- Add scheduled report imports, retries and reconciliation; never conflate raw clicks with conversions.
- Introduce image variants via a separate creative service with asset ownership checks.

## Phase 3 — Controlled automation and commercial beta

- Typed, approved write adapters; enforce daily/per-action spend limits and a kill switch.
- Billing/payout system with legal, tax, settlement and fraud reviews before enabling money movement.
- Constrained bandits or optimization only after measured traffic supports credible experiments.

## Suggested issues

| Priority | Issue | Acceptance |
| --- | --- | --- |
| P0 | Implement tenant RBAC | Cross-tenant reads/writes rejected in integration tests |
| P0 | Add PostgreSQL CI test | Fresh `upgrade head` and concurrent event tests pass |
| P0 | Build advertiser/publisher admin CRUD | Explicit approval state is protected from unauthorized writes |
| P1 | Ship AI draft generator | Three schema-validated variants, all in `draft` |
| P1 | Build recommendations and approval ledger | Only signed-in authorized approver can apply reviewed diff |
| P1 | Add experiment service | Stable random allocation and confidence/uncertainty reporting |
