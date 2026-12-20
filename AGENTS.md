# Repository agent instructions


## Superset merge and history-audit rule (2026-11-18)

Read [.github/MERGE_RULE.md](.github/MERGE_RULE.md) before changing an existing implementation or integrating any branch or PR.
Preserve the supported additive API/behavior superset and select implementations by correctness, predictability, measured performance, then elegance.
Audit all reachable history back to every root, all branches/tags and all PR states for lost code or regressions; preserve append-only history.
Record actual UTC coverage and remaining work in [.github/HISTORY_AUDIT.tsv](.github/HISTORY_AUDIT.tsv); policy installation is not a completed source-history audit.
Prefer verified Apache-2.0 sources and independent implementations while preserving all existing third-party rights; LLM rewriting does not remove license obligations.
Detailed private recipe/proof records remain in canonical Synexia; the compact local policy and checkpoint make the rule discoverable here.
<!-- MERGE-SUPERSET-HISTORY-20261118-2 -->

## MOP SDK: catalogued atoms, patterns and typed unknowns (2026-11-18)

Apply the [canonical Synexia semantic-atom and pattern invariant](https://github.com/hsoliwal/com.synexia/blob/develop/docs/M3-SCALE/invariants/SYNEXIA-UNIVERSAL-API-ATOM-PATTERN-EVOLUTION-1.md) and [MOP-13](https://github.com/hsoliwal/com.synexia/blob/develop/docs/M3-SCALE/invariants/SYNEXIA-MOP-SDK-BIDIRECTIONAL-LATTICE-1.md) before modifying source. Descend repository -> module -> package -> file -> symbols and behavioral atoms; preserve public and binary APIs, effects, ordering, ownership, concurrency, native and resource contracts. Look up known algorithms and patterns by versioned catalogue identity and evidence, then compose verified atoms upward through only the affected parent and caller closure. For any absent or unproven match retain source and register `UNKNOWN_ALGORITHM`, `UNKNOWN_PATTERN` or `UNPROVEN_MATCH` in Synexia's machine-readable semantic inventory, linked from accurate documentation or an already supported annotation. Never manufacture uncompilable tags, force helper extraction, relicense donor expression or infer equivalence from a hash, LLM suggestion or label. Independent files may be analyzed in bounded parallel; canonical mutation and admission are serial, recipe-first and compiler/test/runtime proof-gated. This addition is a policy binding, not evidence that a full Git-history audit, atomization or behavior test has run. Product repositories remain clean postimage receivers, not private recipe or evidence stores.

<!-- m3scale-mop-lock:begin -->
## M3Scale protocol for Machine-Oriented Programming

M3Scale is the scaffolding protocol for Machine-Oriented Programming. FLLDCIM is how the machine moves through it. Apply this protocol to source transformations in this repository.

1. Inventory the project, module, package, file and code element. Identify the observable contract before editing. Extract cohesive private atoms where the caller can compose them while preserving results, effects, evaluation order, exceptions and resource ownership.
2. Prepare independent files in parallel from a sealed baseline. Apply passes serially within each file. Give each pass a bound and record its fixed point, refusal or remaining obligation.
3. Resolve dependencies and affected consumers, including same-package calls and relevant runtime bindings. Use normalized logic hashes, structural hashes and SimHash to nominate reuse. Record pattern roles and the evidence for substitution.
4. Before accepting the combined edits, check each consumer assumption against its provider’s declared guarantees. Bind the combined verification result to the exact source revisions and dependency context. Hold changes with stale or incomplete evidence. Use the repository’s existing review and verification gates for publication.

Policy ID `SYNEXIA-MOP-SDK-CORE-INVARIANTS-1`. Canonical clause SHA-256 `9e649643fd9672b47f0536c4df4394f7bf4b25cce39c4513ae2f439527e80a73` at Synexia revision `43223a4d8673a6c9325de94c28685ee19d27f562`. This local instruction records adoption. Verification of a particular transformation requires its own evidence.
<!-- m3scale-mop-lock:end -->


## Owner directive — MOP / M3Scale scaffolding lock (2026-12-06)
<!-- MOP-SCAFFOLDING-LOCK-20261206 -->

M3Scale is the scaffolding protocol for Machine-Oriented Programming; FLLDCIM is its fractal traversal and verified convergence mechanism. Code becomes protocol. The following immutable owner-approved companion is mandatory for engineering tasks in this repository, subordinate to locked M3Scale and existing stricter product, rights, history and admission constraints:

- [Pinned doctrine](https://github.com/hsoliwal/com.synexia/blob/7b62589b93a4c7783b67a01ddb3a19ad6c56493d/docs/M3-SCALE/invariants/mop-scaffolding-20261206/DOCTRINE.md) — Git blob `29a6d2520622edd4f0f83b0e9a0af0f1419bfab8`.
- [All 15 pinned laws](https://github.com/hsoliwal/com.synexia/blob/7b62589b93a4c7783b67a01ddb3a19ad6c56493d/docs/M3-SCALE/invariants/mop-scaffolding-20261206/LAWS.tsv) — Git blob `1f76e58e8df9a110dec37f6c94cb0b030622721e`.
- Central authority commit: `7b62589b93a4c7783b67a01ddb3a19ad6c56493d`; [central adoption PR](https://github.com/hsoliwal/com.synexia/pull/20475).

Inventory and freeze contracts; atomize cohesive behavioral leaves; compose upstream operations; prepare independent sealed-file candidates in bounded parallelism; index raw SHA-256, structural hash, normalized logic hash and SimHash separately; patternize, annotate and document; verify diff -> lint -> compile -> configured tests -> required runtime; consolidate dependency-closed proof upward and promote serially. Unresolved effects or contracts widen the scope; similarity is not equivalence. Recipe ownership, clean-output boundaries, FOSS/license provenance, proposal-first dedup and all prior gates remain unchanged. Model output is candidate-only. Version changes require explicit owner approval and independent executed evidence. This pointer is not a source transformation, executed behavioral proof, or administrative branch-protection change.

## Priority 0 — M3Scale / Machine-Oriented Programming code-entry invariant (owner-locked 2026-12-06)

Every change that enters this repository follows owner invariant **SYNEXIA-OWNER-LOCK-M3SCALE-MOP-1**, kept in the private Synexia convergence workspace. M3Scale is the scaffolding protocol for Machine-Oriented Programming, and FLLDCIM is how the machine moves through it.

- **Downward:** project → module → package → file → code element. Extract cohesive behavior into private atoms so each upstream method reads as a composition of private and public atoms, and keep its contract unchanged. Cohesion matters more than line count.
- **Across:** independent files may be transformed in parallel. The unit of independence is the **sealed contract**: API/ABI, behavior, exceptions, state, ordering, concurrency, serialization and resources. A change that crosses it is widened to the parent and verified there.
- **Upward:** rebuild dependencies from imports, then resolved symbols, then runtime evidence. Exact, normalized-logic, structural and SimHash fingerprints nominate reuse candidates. They never prove equivalence.
- **Code becomes protocol:** an admitted atom states what it requires, guarantees and can affect, and what evidence makes substitution safe. Unrecognized structure is recorded as typed residue, never guessed.
- **Parallel candidates, serial truth:** workers produce candidates and proofs. Only verified changes advance shared state, through serial admission and merge commits. No model or agent certifies its own output.
- **Verification order:** diff → linter → compile → tests → runtime. Results are recorded literally as PASS, FAIL, HOLD or NOT_RUN.
- **History decides:** inventory history and every PR state before changing an owner, preserve the additive superset, and restore lost code from exact history.

Existing license, provenance, custody and repository-specific rules stay in force. This pointer is a policy record, not evidence that any code has already been transformed or verified.

## One scope per LLM pass, log-driven scaffolding, local Chrome LLM (owner, 2026-12-20)
<!-- MOP-ONE-SCOPE-PER-LLM-PASS-2026-12-20-1 -->
<!-- MOP-STUB-LOG-FILL-2026-12-20-1 -->
<!-- MOP-LOCAL-CHROME-LLM-2026-12-20-1 -->

Every change that enters this repository also follows owner invariants **SYNEXIA-MOP-ONE-SCOPE-PER-LLM-PASS-1**, **SYNEXIA-MOP-STUB-LOG-FILL-1** and **SYNEXIA-MOP-LOCAL-CHROME-LLM-1**, kept in the private Synexia convergence workspace.

- **One scope per LLM pass:** a model works on one bounded scope at a time (one file, one package, one module, one project or one recipe), with that scope's contract sealed and its gate run before the work widens to the next scope. Independent scopes may be prepared in parallel; admission stays serial.
- **Log-driven scaffolding:** stubs generated from the contract log what each method receives, returns and changes. Runs of the stubs and of the reference implementation produce logs; regex rules and extractive summaries mine them into candidate invariants, which only gates or a test oracle promote. Methods are then filled one at a time, and the logs become characterization tests. Logging stays out of shipped product code.
- **Local Chrome LLM first:** because each pass is that small, it goes first to the on-device model of Chrome's built-in AI (Gemini Nano): no per-call cost, and no source leaves the machine. Its answers stay candidates (`MODEL_CANDIDATE`, never self-certified) until diff, lint, compile, tests and runtime pass. Cloud fallback stays off for private sources unless the owner allows it, and an unavailable model means the pass did not run.

Existing license, provenance, custody and repository-specific rules stay in force. This pointer is a policy record, not evidence that any code has already been transformed or verified.
