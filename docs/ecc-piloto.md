# ECC — experimental local pilot

This branch contains original, opt-in standard-library utilities inspired by general patterns in ECC (upstream snapshot 4adeee6732a12d1540f49a4d50a38ce8c97f9a53). No upstream executable code was installed or copied. The modules live in scripts/ecc_pilot rather than the distributed skill package so the existing executable allowlist remains intact.

## Scope and status

- quality_gate: explicit acceptance criteria and artifact hashes; returns ready_for_review, never certifies truth.
- learning_candidates: reviewed, project-scoped incident receipts; distinct evidence and contradictions; no automatic skill promotion.
- context_packet: bounded character budget, explicit omissions, project scope, provenance; not a secret detector or proof of complete memory.
- task_flow: acyclic dependencies, unknown-result reconciliation, ready independent phases; no tool invocation.
- task_flow.metrics: measured duration and cost, with unknowns explicitly reported; no price estimates.
- static_scan: regular-expression risk signals with counts and line numbers; not vulnerability detection or blanket safety certification.

All libraries are opt-in. No background service, hook, provider, external API, privilege escalation, memory write or automatic action is configured. Never read credential stores or send raw transcripts. Actual Codex, ChatGPT, Bibliotecario and automation integration is a separate acceptance phase; test fixtures do not certify it. Production packages remain unchanged.

Run local tests: `python3 -m unittest discover -s tests`. Existing tests and pilot tests should remain green. To remove the pilot, revert only its files/commit after inspecting local modifications. Do not reset production worktrees.

Before any deployment: independent review of provenance and privacy, test actual platform event schemas, measure costs, verify readback, and obtain required authorization for distribution and tool catalog/resguardo.
