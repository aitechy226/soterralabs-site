# Anvil L3 Visual Audit — Status

Date (UTC): 2026-12-23

## Blocker
Deploy-state gate could not be evaluated. The session's network policy does not allow soterralabs.ai.

- `curl https://soterralabs.ai/anvil/pricing` -> proxy HTTP 403 (connect_rejected, host not allowed)
- WebFetch -> getaddrinfo ENOTFOUND soterralabs.ai

Neither the `<h1>Cloud GPU Pricing</h1>` marker nor the populated `pricing-table` could be checked, so the gate result is ambiguous (not "not live"). Step 2 was not attempted.

## Suggested next step
Allow soterralabs.ai in the routine's environment network settings, then re-arm /schedule.

## 2026-12-25 update
Same blocker again: WebFetch of https://soterralabs.ai/anvil/pricing fails with `getaddrinfo ENOTFOUND soterralabs.ai`
(host not in the session's allowed network domains). Deploy gate still unevaluated; Step 2 not started.
Next step: allow soterralabs.ai in the environment network settings, then re-arm /schedule.

---
## Attempt 2026-12-27 (UTC)
Same blocker: curl -> proxy 403 (host not allowed); WebFetch -> ENOTFOUND soterralabs.ai. Gate unevaluable; Step 2 not run.
Next step: allow soterralabs.ai in the routine environment's network settings, then re-arm.
