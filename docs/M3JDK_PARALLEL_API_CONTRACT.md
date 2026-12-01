<!-- SPDX-License-Identifier: Apache-2.0 -->
# TornadoVM fork → M3JDK21 parallel API: integration contract

Status: **M3JDK21 integration proposal; source-fork host API implemented.** The TornadoVM source fork now contains the additive API-only host execution path described below. This document does not claim that the M3JDK21 product has received that implementation, that a device backend has been qualified for the M3 integration, or that a complete parallel compute API has landed in the JDK.

## Current implementation state (2026-12-01)

The source-fork implementation is recorded in [TornadoVM PR #31](https://github.com/hsoliwal/synexia-tornadovm/pull/31), merged on 2026-11-15 at `97adc5e43fb69099f2b850575e739f4d1f621f8a`.

It adds `TaskGraph.host(String)`: ordinary Java task methods execute synchronously on the calling thread through the existing `TaskGraph`, `ImmutableTaskGraph` and `TornadoExecutionPlan` APIs, requiring only the `tornado.api` module. It does not load a device runtime, compiler or backend driver. Device-only operations are rejected rather than simulated. The host path preserves task registration order, captured task argument bindings, caller-owned payload objects, fail-stop exception propagation and existing result/history contracts.

The merged PR reports:
- 236 API source files compiled, including the module descriptor.
- 99 classpath, 100 named-module and 100 linked-image assertions passed.
- Four changed/new production sources passed focused `-Xlint:all,-preview -Werror`.
- Zero removals from the current-fork public/protected declarations and descriptors.
- Linux x86-64 / Temurin 21.0.13 with Java 21 preview enabled.

The same PR explicitly leaves OpenCL, CUDA, Metal, Windows and macOS unqualified. This is a synchronous CPU execution path; `@Parallel` does not create host worker threads. It is not evidence of GPU parity, device acceleration, or an M3JDK21 port.

The source-fork API is currently 8.1.0. The historical optional M3JDK21 runtime lane is pinned to Tornado 7.2.0. Those versions are not interchangeable: API additions can create runtime obligations, and the 8.1 API removed older execution-plan members. Any receiver must use a matched API/runtime pair or an explicitly qualified compatibility adapter.

## Execution-provider taxonomy: do not conflate the CPU lanes

TornadoVM's documented device model already includes multi-core CPUs when a compatible OpenCL runtime/driver is installed. Its loop-parallel API (`@Parallel` / `@Reduce`) and KernelContext API express data parallelism; the runtime/compiler specializes the work for the selected device. This is materially different from the API-only `TaskGraph.host()` path.

Keep these lanes explicit:

| Lane | Execution semantics | Runtime requirement | Current qualification |
|---|---|---|---|
| `TaskGraph.host()` | Ordinary Java, synchronous, caller thread | `tornado-api` only | Linux API-only acceptance in PR #31 |
| TornadoVM OpenCL CPU device | Parallel device work on a multi-core CPU through OpenCL | Matching Tornado runtime, OpenCL ICD and CPU implementation | Not qualified by PR #31; qualify on actual hardware/runtime |
| TornadoVM GPU device | Parallel device work through CUDA/OpenCL/Metal as supported by the build | Matching runtime, compiler, native driver and hardware | Not qualified by PR #31 |
| Native M3 CPU bulk provider | Potential independent Java CPU scheduler for M3 primitive-array workloads | M3-owned implementation | Separate candidate; not implied by host mode |

**Do not build a duplicate ForkJoin/worker-pool backend merely because `TaskGraph.host()` is serial.** First qualify TornadoVM's existing OpenCL CPU path for the target workload and supported machines. Only add an M3-owned native CPU bulk provider if it fills a measured gap: no suitable OpenCL ICD, unacceptable setup/transfer overhead, unsupported platform, or a simpler JDK-native execution contract. If such a provider is added, it must have its own API boundary, bounded scheduler, cancellation and failure semantics, deterministic partitioning and CPU-oracle tests. It must not be falsely represented as TornadoVM host execution.

For Windows qualification, discover the actual OpenCL ICD and CPU device at runtime; do not assume that an OpenCL SDK, GPU driver, or installed header provides a working CPU device. For Linux, qualify a real CPU OpenCL implementation and record its version and device identity. A CPU device is still a device backend: transfer, compilation, synchronization and driver failure semantics remain relevant.

## Ownership and dependency direction

- **hsoliwal/synexia-tornadovm** retains the upstream TornadoVM-compatible `tornado.api` namespace, task graphs, execution plans, explicit transfers, and backend/provider architecture. Do not rename or silently replace exported TornadoVM types.
- **hsoliwal/com.synexia** exclusively owns reusable analysis, recipes, transformation executions, fixtures, evidence, and donor convergence. Any source transformation used for target intake is authored, verified and recorded there.
- **hsoliwal/M3jdk21** owns the eventual JDK-integrated product postimage and target-specific tests. Do not introduce a runtime dependency from `java.base` or HotSpot onto the standalone TornadoVM fork, or copy recipe tooling into M3JDK21.
- M3JDK21's receiving order is String → arrays → collections → AST/compiler → remaining families. The Tornado parallel integration remains behind its actual receiver prerequisites; the existence of the host API does not advance that order or authorize a product landing.
- Use the existing Java/JDK owner for functionality already owned by a standard JDK API; do not create an alternative `jdk.m3.*` class or module just to duplicate it.

## Proposed M3JDK21 API behavior (not implemented in the product)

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

**Explicitly not done by this contract update:** no Java or JNI changes, no M3JDK21 port, no device kernel build, no accelerator test, no benchmark, and no claim of JDK compatibility.
