# Security, privacy and launch gates

**Phase 0 is for local demos and controlled validation only.** Avoid serving it openly to untrusted traffic without the controls below.

## Implemented boundaries

- No secret embedded in SDK; tracking IDs are signed with server-only `AD_TRACKING_SECRET`.
- 24-hour token expiry and constant-time signature check.
- Tracking and click event deduplication through primary/unique constraints.
- Redirect target comes from a stored creative and must use HTTP(S) without user credentials.
- Only approved creative on active campaign and active placement is served.
- No visitor profile fields, cookies or cross-site tracking identifiers in the database.
- Admin metrics require `X-Admin-API-Key`; no public metrics enumeration.

## Required before a public beta

1. Implement OIDC-backed user login, tenant membership RBAC and object-level authorization. Rotate/remove the global admin key.
2. Verify advertiser destination domains and publisher site ownership; review creative assets and advertiser policies.
3. Add edge-level IP-based throttling without permanent raw-IP storage, rate limits, bot filtering, abuse reporting and event fraud detection. Signed tokens alone are not proof of real human views.
4. Harden click redirect destination validation against deceptive hosts and blocked destinations; validate images and link targets at ingestion.
5. Add structured logging, abuse monitoring, alerting, backups, deletion/retention controls, operational runbooks and incident response.
6. Add database migrations and tests against real PostgreSQL including concurrent event ingestion, failure recovery and pacing/budget races.
7. Define privacy notice, data subject rights and any applicable external-transmission disclosure or consent flows; conduct a legal/privacy review for the actual deployment territory and usage.
8. Enforce required ad/PR labels and advertiser substantiation for claims. Guard against deceptive, regulated or prohibited claims and IP-infringing generated imagery.
9. For AI agents, treat advertiser copy, fetched URLs and tool outputs as untrusted; validate structured outputs; never permit free-form tools to alter money or publishing settings.
10. Perform load tests, dependency and secret scans, threat modeling and browser integration tests before accepting real users.

## Data retention proposal

The MVP stores event UUID, creative/placement relation and timestamp; set a provisional raw-event retention policy (e.g. 30 days) only after product/legal review. Public launch should move to daily aggregate reporting with configurable retention and deletion workflows. Do not invent visitor identity through IP + user-agent correlation.

## External reference points

- Japan: Personal Information Protection Commission guidance on browsing histories and personal related information.
- Japan: Telecommunications Business Act external data transmission rules when applicable.
- Japan: Consumer Affairs Agency guidance on ad labels and misleading advertisements.
- OWASP GenAI: prompt injection, tool misuse and excessive agency.
