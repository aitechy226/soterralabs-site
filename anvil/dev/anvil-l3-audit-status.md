# Anvil L3 Visual Audit — Status

Date (UTC): 2026-12-23

## Blocker
Deploy-state gate could not be evaluated. The session's network policy does not allow soterralabs.ai.

- `curl https://soterralabs.ai/anvil/pricing` -> proxy HTTP 403 (connect_rejected, host not allowed)
- WebFetch -> getaddrinfo ENOTFOUND soterralabs.ai

Neither the `<h1>Cloud GPU Pricing</h1>` marker nor the populated `pricing-table` could be checked, so the gate result is ambiguous (not "not live"). Step 2 was not attempted.

## Suggested next step
Allow soterralabs.ai in the routine's environment network settings, then re-arm /schedule.
