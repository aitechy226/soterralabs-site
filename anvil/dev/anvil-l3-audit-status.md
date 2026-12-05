# Anvil L3 Visual Audit — Status

**Date (UTC):** 2026-12-05

## Deploy-State Gate Result

**BLOCKER — Network access denied.**

Attempted to fetch: `https://soterralabs.ai/anvil/pricing`

Result: `getaddrinfo ENOTFOUND soterralabs.ai` — the domain is outside the allowed
network domains for this cloud session. The session cannot resolve external hostnames
under the current network policy.

**Consequence:** Cannot perform the deploy-state gate check (Step 1). Cannot confirm
Wave 1 is live. Per hard constraints, proceeding to Step 2 without gate confirmation
is not allowed.

## What Was Tried

- WebFetch tool call to `https://soterralabs.ai/anvil/pricing`
- DNS resolution failed immediately; no HTTP response received.

## Suggested Next Steps

1. **Allow `soterralabs.ai` in the session's network settings** (see
   https://code.claude.com/docs/en/claude-code-on-the-web for environment network
   policy configuration), then re-fire the schedule.

2. **Alternatively:** If Wave 1 is known to be live, re-run this scheduled task in
   a session that has outbound access to `soterralabs.ai`. The Layer 3 test
   implementation (Step 2) requires no external network — only the local source
   tree — but the deploy gate in Step 1 does.

3. **Or:** Modify the scheduled prompt to skip the deploy-state gate if deploy is
   confirmed by other means (e.g., a CI/CD webhook).

L3 audit deferred — re-arm /schedule for the next attempt.
