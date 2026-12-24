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

<!-- SYNEXIA-FDD-LDD-1:begin -->
## Connect FAQ-driven development (FDD) to log-driven scaffolding (LDD)

For every project, turn each prompt, chat request or TODO into a stable FAQ ID
with an owner, source revision, current answer or gap, existing solution,
requirement, decision, positive test, refusal case and next evidence.
Link design, implementation, tests, operational feedback and documentation
to that ID. A changed answer or dependency reopens its affected callers,
callees, tests and documents. Retain prior evidence and unresolved questions.

Log entry and exit at each applicable boundary, from repository through
project, module, package, file, class, function, imports and behavioral atoms.
Give each method a self-contained contract covering what, how, why, inputs,
outputs, errors, effects, cost, examples and dependencies. Mirror it in docs.
Generate isolated stubs with tested recipes. Delegate to a qualified reference
or fail explicitly. Preserve working behavior during atomization and patternization.
Verify back up to dependent repositories using actual diff, lint, compile,
test and runtime evidence. Keep missing gates open. Use MOP, M3 and CPULLM
on CPU first. Redact private data. Logs describe observations. Summaries,
stub executions and model output cannot approve a release.
<!-- SYNEXIA-FDD-LDD-1:end -->
