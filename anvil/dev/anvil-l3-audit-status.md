# Anvil L3 Visual Audit — status

Date (UTC): 2027-01-01

## Blocker
Deploy-state gate could not be evaluated. WebFetch of https://soterralabs.ai/anvil/pricing failed with
`getaddrinfo ENOTFOUND soterralabs.ai` — the host is not in this cloud session's allowed network domains
(or does not resolve). No HTTP status, h1, or pricing-table observation was possible.

## Tried
- One WebFetch of the pricing URL (no retry, per the error guidance).

## Suggested next step
Allow soterralabs.ai in the routine's environment network settings, then re-arm the schedule.
Step 2 (L3 tests) was NOT started; no production code touched.
