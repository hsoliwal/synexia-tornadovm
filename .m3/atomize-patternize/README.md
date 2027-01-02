# M3 atomize/patternize analysis

This directory is a non-destructive repository-analysis entry point. It does **not** replace the
repository's native build.

By default it runs the mastered read-only composite:

`com.synexia.m3.EveryModuleAtomPatternMastery`

That composite performs strict FILE -> PACKAGE -> MODULE -> PROJECT -> REPOSITORY atom/pattern
coverage and then reuses the canonical regex/String permutation campaign, compiler/JUnit/Java-JNI
mastery evidence and current V6 fan-in. It has no mutation, source-copy, replacement, merge, or
promotion authority.

For the lighter inventory-only lane, set:

```sh
export SYNEXIA_ATOM_PATTERN_RECIPE=com.synexia.m3.EveryModuleAtomPatternApplication
```

## Bootstrap an unbound repository

A rollout branch may intentionally contain only the shared runner/readme/bootstrap scripts and no
`inventory.tsv` yet. Bind that repository's current ordinary Java/POM bytes first:

```sh
bash .m3/atomize-patternize/bootstrap.sh
```

The bootstrap does **not** invoke Maven or OpenRewrite. It creates only
`.m3/atomize-patternize/inventory.tsv` plus transient evidence under `.m3/target`.

If the repository changes later, rebinding is explicit:

```sh
SYNEXIA_REBIND_INVENTORY=1 bash .m3/atomize-patternize/bootstrap.sh
```

A normal run still fails closed when source/POM bytes drift from the bound inventory.

## Content-bound execution

`inventory.tsv` binds the generated envelope to the exact ordinary Java and `pom.xml` bytes seen
when the envelope was created. Before Maven or OpenRewrite is invoked, `run.sh` rebuilds a sorted
`source-files.tsv`, hashes it, and refuses with `M3_SOURCE_CONTENT_DRIFT` or
`M3_SOURCE_FILE_SET_DRIFT` if the repository no longer matches that inventory.

The execution snapshot is retained under `.m3/target/atomize-patternize/`:

- `source-files.tsv` — exact kind/path/byte-count/SHA-256 rows,
- `execution-receipt.tsv` — structural/content/bound roots and selected recipe artifact,
- OpenRewrite/Maven output — analysis evidence only.

An unsuccessful file traversal refuses with `M3_SOURCE_SCAN_FAILED` even when its partial output
matches a previous inventory. No new inventory is bound from such a scan. The current run receipt
starts with `analysisStatus=NOT_RUN`, so a failed preflight cannot leave a previous successful
analysis status as the current result. The content scope remains ordinary Java and POM files;
this is not Kotlin, Gradle, or whole-repository coverage.

The current invocation publishes exactly one terminal analysis status. Before
the selected recipe starts it remains `NOT_RUN`; after a nonzero recipe
invocation it records `FAIL` while preserving the command's exit status;
successful unchanged inputs retain `PASS` or `NO_JAVA_SOURCE_ROOTS`.
The completed receipt is staged and renamed only after status is attached.
This is a single-invocation contract, not a concurrency/locking guarantee.

The runner reads one inventory snapshot, validates its exact BOOTSTRAP_V1
record roster and independently recomputes the structural and bound roots
from the verified Java/POM manifest and historical inspectedFiles count.
Declared POM/root rows and category counts must agree with the actual
manifest before any recipe can start. A malformed or inconsistently
rehashed plan is NOT_RUN. The historical inspectedFiles count is not an
authenticated measurement of current non-Java files; changing those files
does not invalidate the selected Java/POM content contract.

After all requested Maven invocations succeed, the runner repeats the same
Java/POM scan once. It checks the selected content against the initial
digest, the retained manifest against the new scan and the inventory
against its original snapshot. A failed scan or mismatch records `FAIL`
and exits nonzero. The postflight scan leaves the initial manifest in
place. For example, adding a Java file during analysis produces
`M3_POSTFLIGHT_CONTENT_DRIFT` even if the wrapper exits zero. Inspect
the change and restore the intended inputs or explicitly rebind them
before retrying. Changes to the manifest or selected source also keep the
general diagnostic `M3_SOURCE_CHANGED_DURING_ANALYSIS`. The inventory has a
separate `M3_POSTFLIGHT_INVENTORY_DRIFT` diagnostic. If Maven fails, its exit
code takes precedence and the extra scan does not run.

This adds one complete scan per successful analysis. The checks compare
two observations. They cannot detect changes reverted between scans or
changes made after the last observation.

Generated/build/vendor trees remain excluded. File names containing tab, CR, or LF are refused by
the generator because this evidence format is deliberately line-oriented and exact.

## Prerequisite

Install the matching `com.synexia:synexia-openrewrite-recipes` artifact into the Maven repository
visible to this project, then set:

```sh
export SYNEXIA_RECIPE_VERSION=<installed-version>
```

A repository with no Java source is content-verified first and then exits cleanly with
`NO_JAVA_SOURCE_ROOTS`; it does not require Maven or a recipe artifact.

## Regression fixture

```sh
python3 .m3/atomize-patternize/test_scan_failure.py
```

The fixture runs both actual shell entry points on temporary repositories, including partial
traversal, stale receipt and healthy replay cases. It does not install or invoke an external recipe.

## Run

```sh
bash .m3/atomize-patternize/run.sh
```

Existing Maven reactors are used directly. Repositories without Maven build files use a temporary
POM under `.m3/target/atomize-patternize/` and the Java roots from the verified source manifest.

OpenRewrite DataTables are analysis evidence only. Any content drift, parse/dependency/build
failure, or recipe failure is explicit residue to resolve; it is not permission to copy or mutate
donor source.
