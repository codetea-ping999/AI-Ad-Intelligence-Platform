# Software requirements — CodeTea Ad Intelligence

**Version:** 0.1 (2026-11-29)  
**Status:** Target specification. Phase 0 implementation is a subset as identified below.

## 1. Purpose and users

Provide a platform that helps independent advertisers and publishers create, serve, understand and safely improve contextual advertising. A single tenant can act as advertiser, publisher, or both. AI generates suggestions; humans retain control over publication and cost.

### Roles

| Role | Scope and abilities |
| --- | --- |
| Advertiser | Manage campaigns, creatives, objectives, experiment results, approval of own spend |
| Publisher | Register sites and placements, approve allowed categories, view inventory results |
| Tenant admin | Invite members, define policies, review audit logs |
| Platform admin | Moderate abuse and inspect strictly authorized operational metadata |
| AI service | Submit draft content and recommendations, never directly execute unapproved ad-account writes |

## 2. Functional requirements

| ID | Requirement | Priority | Status |
| --- | --- | --- | --- |
| FR-01 | Create organizations and separate tenant data with server-side RBAC | P0 | Schema only; CRUD/RBAC pending |
| FR-02 | Register ad placements with topic category and active/paused state | P0 | Schema + seed; CRUD pending |
| FR-03 | Create campaigns with status and start/end schedule | P0 | Schema + seed; CRUD pending |
| FR-04 | Register creatives and enforce approval before serving | P0 | Implemented selection, manual seed approval |
| FR-05 | Select an eligible contextual ad for a placement | P0 | Implemented |
| FR-06 | Record impressions and clicks idempotently, without cross-site identity tracking | P0 | Implemented |
| FR-07 | Provide authenticated aggregate campaign metrics (impressions, clicks, CTR) | P0 | Implemented with single admin API key |
| FR-08 | Provide simple embeddable SDK including advertising label | P0 | Implemented |
| FR-09 | Draft ad text variants via an AI model | P1 | Planned |
| FR-10 | Analyze campaign results and produce evidence-linked, uncertainty-aware suggestions | P1 | Planned |
| FR-11 | Enforce explicit human approval, revision history, audit and rollback for changes | P1 | Planned |
| FR-12 | Randomized A/B allocation, holdout and reporting | P1 | Planned |
| FR-13 | Import Google/Meta reports via user-authorized read-only adapters | P2 | Planned |
| FR-14 | Apply authorized spend/creative changes subject to limits and policy checks | P3 | Planned |
| FR-15 | Billing and publisher revenue sharing | P3 | Planned; excluded from MVP |

## 3. Non-functional requirements

- **Isolation:** tenant/role boundaries enforced on every administrative read/write; current admin-key prototype must be replaced before external onboarding.
- **Security:** HTTPS at public edge, no production default secret, least-privilege credentials, signed events, validation and audit.
- **Privacy:** no device fingerprint, cross-site visitor ID, or behavioral audience profile in Phase 0. Collect only event and campaign IDs plus timestamps; avoid raw IP retention in application storage.
- **Performance target:** p95 ad-response latency <200 ms under a documented baseline load, with no LLM in the serving hot path (target; not yet benchmarked).
- **Reliability:** duplicate event submissions must not double-count; 204 when no eligible creative exists; reporting should be reproducible.
- **Accessibility:** label advertisements, keyboard-usable links, accessible text alternatives, WCAG-oriented dashboard design in later phases.
- **Observability:** request/error rates, failed beacons and worker health; structured audit logs without visitor identifiers.

## 4. Phase 0 acceptance tests

1. Active placement + active campaign + approved creative in the same category returns one ad and signed URLs.
2. Missing/paused placement, paused or future campaign, and unapproved creative return HTTP 204.
3. Duplicate impression and duplicate click do not inflate aggregate metrics.
4. A click before its visibility beacon creates only one associated impression.
5. Invalid, tampered or expired tracking token is rejected.
6. Administrative campaign metrics reject requests without the secret key.
7. An HTML demo uses the SDK to display an `広告` label and make a tracking request.
8. The Alembic initial upgrade and downgrade execute on a fresh test database.

## 5. Explicit non-goals for Phase 0

- RTB exchanges, DSP/SSP integrations, real-money auctions, payouts or billing.
- User-level retargeting, third-party cookies, location/health targeting or user identity resolution.
- Real ad-platform write access or unattended model-driven budget changes.
- Verified ad-fraud detection or guaranteed financial-grade impression reporting.

## 6. Open decisions

- First pilot inventory: a personal project site (requires ownership verification) or a dedicated demo site.
- Whether future tenant roles use managed OIDC or a self-hosted identity provider.
- AI provider and data-retention agreements; creative licensing and image generation policy.
- Rate/volume limits, campaign billing semantics and publisher compensation before public launch.
