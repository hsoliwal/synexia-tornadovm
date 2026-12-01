<!-- SPDX-License-Identifier: Apache-2.0 -->
# TornadoVM fork → M3JDK21 parallel API: integration contract

Status: **Source-fork host API and bounded M3JDK21 optional-image integration implemented and qualified.** This contract distinguishes the merged receiver and its recorded OpenCL CPU evidence from the outstanding workload, platform, performance, and broader automatic-offload gates.

## Current implementation state (2026-12-01)

[TornadoVM PR #31](https://github.com/hsoliwal/synexia-tornadovm/pull/31) was merged on 2026-11-15 in `1cd1051a761312b41037b2aa8723bf51e584942f`. Its reviewed head `97adc5e43fb69099f2b850575e739f4d1f621f8a` is the source pin in the reviewed 559-file modern image lock.

It adds `TaskGraph.host(String)`: ordinary Java task methods execute synchronously on the calling thread through the existing `TaskGraph`, `ImmutableTaskGraph` and `TornadoExecutionPlan` APIs, requiring only the `tornado.api` module. It does not load a device runtime, compiler or backend driver. Device-only operations are rejected rather than simulated. The host path preserves task registration order, captured task argument bindings, caller-owned payload objects, fail-stop exception propagation and existing result/history contracts.

The merged PR reports:
- 236 API source files compiled, including the module descriptor.
- 99 classpath, 100 named-module and 100 linked-image assertions passed.
- Four changed/new production sources passed focused `-Xlint:all,-preview -Werror`.
- Zero removals from the current-fork public/protected declarations and descriptors.
- Linux x86-64 / Temurin 21.0.13 with Java 21 preview enabled.

The same PR explicitly leaves OpenCL, CUDA, Metal, Windows and macOS unqualified. This is a synchronous CPU execution path; `@Parallel` does not create host worker threads. It is not evidence of GPU parity, device acceleration, or an M3JDK21 port.

The source-fork API is currently 8.1.0. The historical optional M3JDK21 runtime lane is pinned to Tornado 7.2.0. Those versions are not interchangeable: API additions can create runtime obligations, and the 8.1 API removed older execution-plan members. Any receiver must use a matched API/runtime pair or an explicitly qualified compatibility adapter.

### M3JDK21 receiving evidence (observed 2026-12-01)

The bounded optional-image integration and registry correction are already merged in [M3JDK21 #3495](https://github.com/hsoliwal/M3jdk21/pull/3495) and [#3500](https://github.com/hsoliwal/M3jdk21/pull/3500); the canonical recipes and qualification are merged in [Synexia #19570](https://github.com/hsoliwal/com.synexia/pull/19570) and [#19600](https://github.com/hsoliwal/com.synexia/pull/19600).

At the [observed M3JDK21 revision](https://github.com/hsoliwal/M3jdk21/commit/ba639bf560aeed2096bad28146d86bbcd2f2ee57), the [modern source lock](https://github.com/hsoliwal/M3jdk21/blob/ba639bf560aeed2096bad28146d86bbcd2f2ee57/make/tornado/source-lock.json) contains 715 unique paths and 16 source-module entries and pins [TornadoVM 8.1.0 revision 7062f826](https://github.com/hsoliwal/synexia-tornadovm/commit/7062f826967b7cd7d3af4b628f8d8154a0dfbc30). This is a matched modern source lane, not a claim that the historical 7.2.0 runtime is compatible with the 8.1.0 API. The number of source-lock module entries is not the installed module count of every image.

The [canonical native acceptance record](https://github.com/hsoliwal/com.synexia/blob/6af28078b446ae9ad5b9ee15d8f38d9bda7f57f1/synexia-openrewrite-recipes/crates/m3-tornado-product-source-20261129/revisions/20261129-native-cpu/qualification/tornado/TORNADO-ACCEPTANCE.json) reports successful linked-image execution on a real OpenCL CPU device: the same original 3,332 checks in each of three configurations (reviewed OpenCL, current OpenCL, and current OpenCL/CUDA/Metal module set). CUDA and Metal were installed in the last configuration but were not executed. The [linked-image evidence](https://github.com/hsoliwal/com.synexia/blob/8b00adc64ae904c20551ee87635fb5267d59c6dc/synexia-openrewrite-recipes/crates/m3-tornado-product-source-20261129/revisions/20261129-linked-images/README.md) also records the 100-assertion API-only host test on the reviewed linked image.

These receipts identify source-built JDK base 430ba9e2 and the reviewed 3b79daed / later 054bce optional layers; they do not constitute a fresh full build of the December 1 master. PoCL used a supported native topology fallback exposing one compute unit, so multicore scaling and performance remain unestablished. The [native qualification README](https://github.com/hsoliwal/com.synexia/blob/6af28078b446ae9ad5b9ee15d8f38d9bda7f57f1/synexia-openrewrite-recipes/crates/m3-tornado-product-source-20261129/revisions/20261129-native-cpu/README.md#real-cpu-platform) explains the fallback, and the [kernel proof](https://github.com/hsoliwal/com.synexia/blob/6af28078b446ae9ad5b9ee15d8f38d9bda7f57f1/synexia-openrewrite-recipes/crates/m3-tornado-product-source-20261129/revisions/20261129-native-cpu/qualification/pocl/kernel-proof.log) records `compute_units: 1`. The dedicated primitive-array leaf below, Windows/macOS, physical GPU/CUDA/Metal execution, and broader JDK integration gates remain separate.

## Execution-provider taxonomy: do not conflate the CPU lanes

TornadoVM's documented device model already includes multi-core CPUs when a compatible OpenCL runtime/driver is installed. Its loop-parallel API (`@Parallel` / `@Reduce`) and KernelContext API express data parallelism; the runtime/compiler specializes the work for the selected device. This is materially different from the API-only `TaskGraph.host()` path.

Keep these lanes explicit:

| Lane | Execution semantics | Runtime requirement | Current qualification |
|---|---|---|---|
| `TaskGraph.host()` | Ordinary Java, synchronous, caller thread | `tornado-api` only | Linux API-only acceptance in PR #31; reviewed M3JDK linked-image host test also passed |
| TornadoVM OpenCL CPU device | Device work on a CPU through OpenCL | Matching Tornado runtime, OpenCL ICD and CPU implementation | Bounded real Linux CPU execution passed in the merged M3JDK qualification; multicore scaling and the dedicated primitive-array leaf remain separate |
| TornadoVM GPU device | Parallel device work through CUDA/OpenCL/Metal as supported by the build | Matching runtime, compiler, native driver and hardware | Not qualified by PR #31 |
| Native M3 CPU bulk provider | Potential independent Java CPU scheduler for M3 primitive-array workloads | M3-owned implementation | Separate candidate; not implied by host mode |

**Do not build a duplicate ForkJoin/worker-pool backend merely because `TaskGraph.host()` is serial.** First qualify TornadoVM's existing OpenCL CPU path for the target workload and supported machines. Only add an M3-owned native CPU bulk provider if it fills a measured gap: no suitable OpenCL ICD, unacceptable setup/transfer overhead, unsupported platform, or a simpler JDK-native execution contract. If such a provider is added, it must have its own API boundary, bounded scheduler, cancellation and failure semantics, deterministic partitioning and CPU-oracle tests. It must not be falsely represented as TornadoVM host execution.

For Windows qualification, discover the actual OpenCL ICD and CPU device at runtime; do not assume that an OpenCL SDK, GPU driver, or installed header provides a working CPU device. For Linux, qualify a real CPU OpenCL implementation and record its version and device identity. A CPU device is still a device backend: transfer, compilation, synchronization and driver failure semantics remain relevant.

## Ownership and dependency direction

- **hsoliwal/synexia-tornadovm** retains the upstream TornadoVM-compatible `tornado.api` namespace, task graphs, execution plans, explicit transfers, and backend/provider architecture. Do not rename or silently replace exported TornadoVM types.
- **hsoliwal/com.synexia** exclusively owns reusable analysis, recipes, transformation executions, fixtures, evidence, and donor convergence. Any source transformation used for target intake is authored, verified and recorded there.
- **hsoliwal/M3jdk21** owns the JDK-integrated product postimage and target-specific tests, including the merged bounded optional-image receiver. Do not introduce a runtime dependency from `java.base` or HotSpot onto the standalone TornadoVM fork, or copy recipe tooling into M3JDK21.
- M3JDK21's receiving order is String → arrays → collections → AST/compiler → remaining families. Any additional Tornado parallel integration remains behind its actual receiver prerequisites; the existence of the host API and bounded receiver does not advance that order or authorize further product landing.
- Use the existing Java/JDK owner for functionality already owned by a standard JDK API; do not create an alternative `jdk.m3.*` class or module just to duplicate it.

## Proposed broader M3JDK21 offload behavior (not established by the bounded receiver)

An additive M3 parallel operation will be eligible for offload only when a mechanically checked, pure-data kernel can preserve the specified Java contract. The CPU oracle is the ordinary Java algorithm. A parallel CPU implementation may be provided by a qualified TornadoVM OpenCL CPU device or, only if justified by evidence, a separately owned M3 native bulk provider. API design must state: input/output aliasing, exception timing, memory visibility, cancellation, interrupt behavior, result ordering, overflow and IEEE-754 requirements, supported data layouts, and plan/device ownership.

TornadoVM's existing `TaskGraph` → `snapshot()` → `TornadoExecutionPlan` model remains available without wrapping or altering it. An M3 caller should be able to opt into a backend policy while leaving the existing TornadoVM API unchanged. No claimed automatic GPU conversion of arbitrary Streams, collectors, `java.util` methods, Strings, JNI pointers, or object graphs.

The API-only host mode is a useful serial CPU correctness path and an executable contract surface. It must not be described as parallel CPU scheduling, and it must not be conflated with either TornadoVM's OpenCL CPU device or a separate M3 CPU bulk provider.

## Admission invariants

1. **Compatibility first:** frozen public signatures, original exception and observable behavior, unchanged JPMS exports; prove additions separately from refactors.
2. **CPU oracle:** compare against the original Java algorithm, including edge cases and deterministically generated adversarial fixtures.
3. **Eligibility:** accept only independently proven kernels and supported data types; reject unsafe aliasing, mutable shared state, unsupported callbacks, or uncertain purity rather than guessing.
4. **Execution plan:** make snapshot, input/output transfer frequency, explicit result retrieval, lifetime and `close()` behavior visible. A snapshot is not a deep copy of every input.
5. **Failure policy:** prohibit silent fallback after a partially committed externally observable side effect. Record whether failure was before launch, during execution, during transfer, or after publication.
6. **Numerics:** do not claim bit-for-bit floating-point equivalence across devices unless tested for the selected precision, operations, compiler and device. Reduction order must be explicit.
7. **Cost model:** offload only when measured end-to-end cost (kernel preparation + transfers + synchronization + execution + retained memory) improves upon an independently measured CPU baseline.
8. **Backend qualification:** OpenCL CPU, CUDA, OpenCL GPU and Metal availability is discovered and tested on actual hardware; a POM profile or device listing alone proves no kernel parity.
9. **Provenance:** preserve TornadoVM's original copyright and license, donor licensing obligations, source seals, and separate product-level acceptance.
10. **Fixed point:** any Synexia recipe must show deterministic replay, refusal on incompatible preimages and an idempotent second application before target intake.

## Smallest next executable leaf

The next M3 compute leaf remains a dedicated test-first CPU range kernel with a pure primitive-array transform and an explicitly specified result-order contract. Establish the ordinary Java implementation as the oracle first. Then execute the same leaf through the existing TornadoVM OpenCL CPU device where a real compatible OpenCL CPU runtime is available. Keep `TaskGraph.host()` as the API-only serial control. This three-way comparison distinguishes algorithm correctness, task-graph correctness and genuine parallel CPU-device execution.

Add an optional GPU adapter only after the CPU-device leaf's API, memory behavior and tests pass. Compare all paths for empty, singleton, odd-sized, large and boundary inputs; check input immutability, output aliasing, multiple executions, host mutation between runs, under-demand transfers and plan closure. Include deterministic reduction cases and explicitly classify floating-point tolerances. Avoid exposing new public types until API review.

## Verification order / stop conditions

1. Inventory exact current source commits, exported APIs, module graph, required JDK and build profiles. Record the exact API and runtime versions together.
2. Put contract, ownership, license mapping and negative cases into Synexia's canonical work item.
3. Generate the implementation candidate using the reviewed Synexia recipe; retain before/after file hashes.
4. Patch the isolated leaf, then lint, compile, test, run the serial Java oracle, and only then run CPU-device differential tests. Preserve logs and precise command outcomes.
5. Record the OpenCL ICD vendor/version, platform/device identity, driver version, compiler options and target OS. Qualify GPU backends separately.
6. Qualify target-specific jtreg/HotSpot/JNI tests only if a JDK postimage is admitted. Benchmark only after correctness and matched inputs are established.
7. Stop on unsupported behavior, missing hardware, mismatched signatures, incomplete evidence, or violation of the M3JDK21 receiving gate. Never promote a passing source-level or donor test as a release claim.

## Existing source maps

- [Fork component guide](COMPONENT_GUIDE.md) and [module inventory](COMPONENT_INVENTORY.md)
- [Host/device execution and transfer lifecycle](HOST_DEVICE_LIFECYCLE.md)
- [Host API implementation and acceptance instructions](PARALLEL_API.md)
- [TornadoVM programming model](https://tornadovm.readthedocs.io/en/latest/programming.html)
- [TornadoVM introduction and CPU device support](https://tornadovm.readthedocs.io/en/latest/introduction.html)
- [Build and test commands](../BUILD_AND_RUN.md)
- [M3JDK21 CPU device qualification plan](M3JDK21_CPU_DEVICE_QUALIFICATION.md)
- [M3JDK21 receiving instructions](https://github.com/hsoliwal/M3jdk21/blob/master/AGENTS.md)
- [M3JDK21 porting invariant](https://github.com/hsoliwal/M3jdk21/blob/master/m3/docs/m3jdk21-porting-invariant.md)

**Explicitly not done by this documentation update:** no Java or JNI changes, no new M3JDK21 port, no new device kernel build or accelerator test, no benchmark, and no broader JDK compatibility claim. Prior execution evidence is linked above, not rerun by this update.
