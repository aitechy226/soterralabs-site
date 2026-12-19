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


---

# Anvil L3 audit status — 2026-12-19 (UTC)

## Blocker
Deploy-state gate could not be evaluated. WebFetch https://soterralabs.ai/anvil/pricing failed:
`getaddrinfo ENOTFOUND soterralabs.ai` — the host is outside this session's allowed network domains (or does not resolve).

## Observed
- HTTP status: none (DNS failure)
- `<h1>Cloud GPU Pricing</h1>`: unknown
- populated `table.pricing-table`: unknown

## Tried
- One WebFetch of the pricing URL. Not retried, per the environment guidance.

## Suggested next step
Allow soterralabs.ai in the environment's network settings, then re-arm /schedule. Step 2 was not started.
