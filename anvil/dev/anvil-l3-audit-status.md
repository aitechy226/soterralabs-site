# Anvil L3 audit status — 2026-12-21 (UTC)

**Blocker:** deploy-state gate could not be evaluated.

- WebFetch https://soterralabs.ai/anvil/pricing failed: `getaddrinfo ENOTFOUND soterralabs.ai`.
- The cloud session's network policy does not allow soterralabs.ai (or the host does not resolve).
- Status code and markers (`<h1>Cloud GPU Pricing</h1>`, populated `table.pricing-table`) are therefore unknown. Not treated as "not live" — the result is ambiguous.

Step 2 (Layer 3 tests) was not started.

**Suggested next step:** add soterralabs.ai to the environment's allowed network domains, then re-arm the schedule.
