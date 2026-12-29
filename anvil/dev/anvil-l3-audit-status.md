# Anvil L3 Visual Audit — status (2026-12-29 UTC)

**Blocker:** deploy-state gate could not be evaluated.

- WebFetch https://soterralabs.ai/anvil/pricing failed: `getaddrinfo ENOTFOUND soterralabs.ai`.
- The cloud session's network policy does not allow soterralabs.ai (or the host does not resolve).
- Neither marker (`<h1>Cloud GPU Pricing</h1>`, populated `table.pricing-table`) could be checked, so the gate is ambiguous. Step 2 was not attempted.

**Suggested next step:** allow soterralabs.ai in the environment's network settings and re-arm the schedule (or tell the agent to skip the gate).
