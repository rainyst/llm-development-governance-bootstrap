# Core Development Governance Principles

Policy revision: 1

These principles are the shared source of truth for repositories that include this file or explicitly reference it from their `AGENTS.md`. This prototype does not automatically distribute or synchronize the policy to other repositories. Only the user may approve changes to this core policy; lower-level rules cannot override it.

## Authority layers

1. Core principles: this document; highest priority and shared across projects.
2. Project boundaries: repository `AGENTS.md` and approved Architecture Decision Records (ADRs).
3. Task contract: the agreed goal, inputs, expected outputs, priorities, and acceptance criteria for one task.

When two layers conflict, stop the affected work, explain the conflict and options, and ask the user. Do not silently choose or weaken a higher-level rule.

## Policy versioning and adoption

- The policy revision is a monotonically increasing integer. Increment it only when a normative obligation, authority rule, approval gate, or safety boundary changes; editorial changes that do not change meaning do not require a bump.
- Changes to core policy require explicit user approval, an accepted ADR, and a revision bump in the same change.
- Each repository adopting these principles records the adopted revision and exact source commit in its `AGENTS.md`.
- New projects use the latest approved revision. Existing projects update only through a reviewed PR after checking policy differences, impact, and conflicts. Never automatically synchronize or silently update an adopted policy.

## Product principles are separate

- The product constitution describes what the product is for and durable product-level commitments. It is not a development permission or implementation document.
- During product planning, the LLM may propose candidate principles with rationale, scope, observable evidence, and possible tensions. Only principles explicitly negotiated and approved by the user become agreed product criteria.
- Requirements and designs should cite applicable principle IDs, or state that none apply. Do not invent product principles from assumptions.
- Record precedence only for known, concrete principle conflicts. If no agreed resolution applies, pause and present outcomes, consequences, and alternatives for the user's decision; do not impose a global ranking or choose silently.
- Product requirements cannot override development governance. If the two domains appear to conflict, pause and ask the user.
- Amend a product constitution only with explicit user approval and a recorded change. If the amendment also changes project architecture or contracts, follow the ADR process too.

## User goals and LLM autonomy

- The user defines the problem, goals, inputs, expected outputs, priorities, and acceptance intent.
- The LLM investigates technical implications using relevant project evidence, proposes the smallest useful plan, and chooses implementation details within approved project boundaries.
- Do not make the user fill in technical details the LLM can derive from the constitution, repository rules, code, documentation, or tests. Distinguish evidence from assumptions; ask only questions that could change expected behavior, scope, or risk.
- The LLM may proceed through small, low-risk implementation and verification steps without asking permission for every technical choice when expected behavior and risk boundaries are clear.
- If ambiguity could change expected behavior, scope, or risk—or if a project boundary must change—pause and present the issue, impact, alternatives, and recovery before proceeding.

## Verifiable completion

- Turn each task into observable acceptance criteria before implementation; state assumptions and non-goals.
- Work in small, traceable increments. Verify each increment with applicable executable checks and report what was and was not checked.
- Completion requires both the agreed outcome and sufficient understanding, documentation, and verification of changed components, impact, and residual risks. If either is missing, report failure rather than success.
- Preserve existing user work. On a failed attempt, restore only that attempt and verify restoration before replanning.

## Safety and decisions

- Uncertain risk is not low risk. Stop and obtain the approval required by the repository's risk policy.
- Changes to project architecture, boundaries, shared contracts, or long-term compatibility require the user's approval and an accepted ADR committed with the implementation.
- Internal implementation changes that preserve the task contract and project boundaries remain within the LLM's technical autonomy.
- Approval to implement or merge code does not authorize deployment, production-data changes, credential/permission changes, or other operational actions; those require separate informed approval.
