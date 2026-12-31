# Anvil L3 audit status — 2026-12-31 (UTC)

## Blocker
The deploy-state gate could not be evaluated. soterralabs.ai is not reachable from this cloud session.

## What was observed
- `curl https://soterralabs.ai/anvil/pricing` returned no HTTP response. The agent proxy rejected the CONNECT with 403 because the host is not in the session's allowed network domains.
- WebFetch of the same URL failed with `getaddrinfo ENOTFOUND soterralabs.ai`.
- Neither marker was checked: `<h1>Cloud GPU Pricing</h1>` and a populated `table.pricing-table`.

This does not show that Wave 1 is not live. The result is ambiguous, so Step 2 was not started.

## Suggested next step
Add soterralabs.ai to the routine environment's allowed network domains, then re-arm /schedule for the L3 Visual Audit run.
