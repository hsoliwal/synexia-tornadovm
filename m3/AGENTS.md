<!-- SPDX-License-Identifier: Apache-2.0 -->
# M3 overlay rules

Scope: this directory, not permission to change the rest of TornadoVM.

- Read upstream.properties and README.md before proposing a change.
- Preserve upstream bytes, paths, licenses, histories and supported backends/JDKs.
- Java 21; deterministic, bounded, mechanical-first. Reuse Git and upstream APIs.
- Keep source custody separate from runtime dependency selection and hardware qualification.
- Prove diff -> lint -> compile -> tests -> runtime in that order, recording NOT_EXECUTED honestly.
- Do not add private email, credentials, machine paths or private source archives to this public fork.
- Do not fetch, install software, initialize all submodules, enable upstream release workflows,
  publish packages, update master, merge PRs or force-push without explicit authorization.
- Never claim a source pin establishes safe execution, correct output or acceleration.

<!-- SYNEXIA-LDD-INHERIT-1 -->
## Log-Driven Scaffolding Development (LDD)

Apply the [repository LDD rule](../AGENTS.md) to code, tests and documentation in this scope. Start with a chat request or TODO. Trace contracts, imports, callers and callees down to each atom. Log redacted observations on entry, return and failure. Use MOP, M3 and CPULLM on CPU to review gaps. Keep unfinished stubs isolated and preserve working behavior. Verify affected callers and each parent on the way up. A log or summary alone cannot pass a gate. Keep stricter local rules in force.

<!-- MOP-RDE-1 -->
## MOP-RDE-1 · Recursive design and verification

For each work item, including repairs, proposals, documentation and tests, apply these four steps at the smallest affected scope. Keep the record proportional to the change.

1. Discover the requirement, actor, nouns, verbs, constraints, source revision, open questions and acceptance conditions.
2. Structure the high-level design. Identify owners, services, interfaces, trust boundaries and affected callers.
3. Realize the detailed design. Check existing libraries, donors and recipes before adding code. Record the selected stack, middleware, algorithm, provenance, license and compatibility gaps. Preserve existing contracts.
4. Validate with positive and negative cases. Trace intent down to the changed unit and evidence back to its consumers. Record diff, lint, compile, tests and runtime results separately. Distinguish PASS, FAIL, HOLD, NOT_RUN and NOT_COVERED. Treat summaries and model suggestions as candidates.

Turn each unresolved, contradicted or withdrawn FAQ into a source-linked requirement for the next pass. Recheck affected dependents until no new questions arise. A stable list can still have open work. Respect stricter local rules, privacy, licensing and approval requirements. This guidance grants no access or release authority.
<!-- /MOP-RDE-1 -->
