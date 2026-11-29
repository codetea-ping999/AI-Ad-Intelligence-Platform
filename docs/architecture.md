# Architecture and technical decisions

## Phase 0 topology

```mermaid
flowchart TD
  Browser[Demo page and ad SDK] -->|GET /v1/serve| API[FastAPI]
  Browser -->|POST impression / GET click| API
  API --> DB[(PostgreSQL or SQLite)]
  Seeder[Manual seed CLI] --> DB
  API -->|302 to approved destination| Advertiser[Advertiser website]
```

1. The serving API filters for active placement, approved creative, matching contextual category and active campaign within its UTC schedule.
2. Among eligible creatives it makes a weighted random choice (no behavioral targeting, no model inference).
3. It issues an HMAC-SHA256 signed token with random impression UUID, creative UUID, placement UUID, and timestamp. The token expires after 24 hours.
4. The browser SDK displays a clearly marked ad and sends a beacon after 50% visibility for one second. Tracking uses no cookies or browser fingerprint.
5. The click endpoint verifies the same token, ensures impression presence, de-duplicates click events, and redirects to a preconfigured HTTP(S) URL.
6. Aggregate metrics count unique impressions and one click per impression. The only administrative API currently uses a single development key.

## Data ownership and future multi-tenancy

- Advertiser owns a campaign; publisher owns a placement; a serving decision references both.
- Enforce access from authenticated membership at API/query boundaries before introducing any external tenant self-service.
- Keep AI recommendations and approvals distinct from `campaigns` and `creatives` so AI cannot bypass publication gates.
- Later store daily materialized aggregates and retain raw event records only according to an explicit retention policy.

## AI integration, Phase 1+

```mermaid
flowchart TD
  Metrics[Aggregate campaign metrics] --> Analysis[Analysis agent]
  Brief[Advertiser brief] --> Creative[Creative agent]
  Analysis --> Proposal[Structured recommendation]
  Creative --> Proposal
  Proposal --> Policy[Deterministic policy checks]
  Policy --> Approval[Human approval]
  Approval --> Publisher[Authorized ad change]
```

All generated ads are **draft** until validated and approved. Ad-account mutation connectors must never be directly callable by the language model. They accept only policy-approved, typed actions and idempotency keys. Keep experiments randomized with clear attribution boundaries; do not interpret CTR-only evidence as incremental revenue growth.

## Tradeoffs

- **FastAPI + SQLAlchemy:** familiar Python stack for AI integrations; serving can be moved to a lower-latency process later if traffic justifies it.
- **PostgreSQL in Compose, SQLite in tests:** migration portable for prototypes; concurrent performance and strict transactional semantics must be tested on PostgreSQL before release.
- **Browser ES module:** no build dependency for the pilot; package into a versioned npm SDK and add browser compatibility tests later.
- **HMAC tokens + no user identity:** tamper-resistant attribution reference, not bot detection or ad-fraud protection.
- **Random selection:** measurable baseline; adaptive bandits require experimental evidence and a fair exploration policy.
