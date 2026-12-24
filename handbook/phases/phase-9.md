# Phase 9 · Independent engineering reviews

**Specification only. No review has begun.** Entry follows the Phase 8 decision, a recorded source set and the outstanding human acceptance decisions. These assignments do not satisfy the existing pre-release reviews.

| Independent responsibility | Scope | Deliverable |
|---|---|---|
| Claude Opus 5.6 · multiplayer and networking | Authority, replication, transport, prediction and replay, correction spikes, reconnection, congestion, room isolation, observed LAN and host behaviour | Reproducible findings, traces, resource budgets and prioritised recommendations |
| GPT-6.3 Astra · core engine foundations | Wasm lifecycle, state and migration, scheduling, process supervision, renderer and physics boundaries, determinism, memory, observability and maintainability | Independent report with reproduction cases, confidence, counterexamples and proposed engineering decisions |
| Dedicated security reviewer · separate assignment | Independent assessment of trust boundaries, sandbox, hostile data, package loading, signing identities, secrets, permissions and release chain | Private findings and remediation plan through the security reporting channel. No public incident details |

## Method and exit

1. Freeze immutable revisions and preserve the original acceptance data, including misses. Record reviewer identity, version, environment, commands, time limits and conflicts. Keep reviewers independent until their reports are submitted.
2. Separate observed failure, risk and opinion. Each finding needs impact, evidence, frequency, a proposed regression check and ownership. A reviewer flags issues belonging to another assignment without absorbing its remit.
3. The owner reconciles disagreements against reproductions. Record severity and disposition, retest criteria and residual risk. Protect sensitive reports and publish a sanitized summary only when cleared.
4. Exit when all three reports and the owner’s decision exist, release blockers have owners and explicit disposition, and a separate plan covers the next work. No implementation, broad optimization or feature expansion is authorized here.
