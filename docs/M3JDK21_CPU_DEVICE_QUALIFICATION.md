<!-- SPDX-License-Identifier: Apache-2.0 -->
# M3JDK21 parallel CPU device qualification

Status: **dedicated primitive-array workload qualification plan; existing bounded OpenCL CPU execution is separately evidenced.** No new device execution or multicore speedup is claimed by this plan.

This plan defines the next dedicated workload milestone for M3JDK21's TornadoVM optional image. It gives separate acceptance criteria for serial host execution and OpenCL CPU device execution.

## 1. Three execution paths that must never be conflated

| Path | Meaning | Current status |
|---|---|---|
| Ordinary Java oracle | The application's original sequential algorithm | Must be implemented independently for each workload |
| `TaskGraph.host(String)` | API-only task execution on the calling thread, no runtime or driver | Implemented and merged in PR #31; not parallel |
| TornadoVM OpenCL CPU device | Kernel execution through the existing OpenCL driver/provider on a real CPU device | Existing backend and bounded M3JDK21 native CPU qualification; this workload/platform qualification is outstanding |

GPU execution is an additional independently qualified path. A future M3-owned native CPU bulk provider is also a separate path, not an alias for `TaskGraph.host()`.

**Architecture rule:** do not add a duplicate ForkJoin/worker-pool backend merely because the API-only host path is serial. First measure and qualify the existing OpenCL CPU device. Consider an M3-native provider only after documenting a concrete gap (unavailable ICD, unsupported target, unacceptable setup/transfer cost, or a required JDK-native contract that TornadoVM cannot provide).

### Previously executed receiver qualification (readback 2026-12-01)

See the [receiving evidence in the integration contract](M3JDK_PARALLEL_API_CONTRACT.md#m3jdk21-receiving-evidence-observed-2026-12-01) and [canonical native acceptance record](https://github.com/hsoliwal/com.synexia/blob/6af28078b446ae9ad5b9ee15d8f38d9bda7f57f1/synexia-openrewrite-recipes/crates/m3-tornado-product-source-20261129/revisions/20261129-native-cpu/qualification/tornado/TORNADO-ACCEPTANCE.json). The already merged M3JDK21 optional-image qualification executed the same 3,332 original checks in three linked-image configurations on a real Linux OpenCL CPU device. The supported PoCL fallback exposed one compute unit, not proof of multicore scaling. The dedicated primitive-array workload and its independent Java oracle below still require their own tests, and Windows and physical accelerator execution remain unqualified.

## 2. Repository baseline and ownership

- TornadoVM fork: `hsoliwal/synexia-tornadovm`; current API line is 8.1.0.
- Host API implementation: [PR #31](https://github.com/hsoliwal/synexia-tornadovm/pull/31).
- This qualification contract: [PR #37](https://github.com/hsoliwal/synexia-tornadovm/pull/37).
- API module: `tornado-api`; OpenCL backend module: `tornado-drivers/opencl`; runtime module: `tornado-runtime`.
- Existing component map: [COMPONENT_GUIDE.md](COMPONENT_GUIDE.md); source/package/module coverage: [COMPONENT_INVENTORY.md](COMPONENT_INVENTORY.md); lifecycle review: [HOST_DEVICE_LIFECYCLE.md](HOST_DEVICE_LIFECYCLE.md).
- TornadoVM's [8.1 programming guide](https://tornadovm.readthedocs.io/en/latest/programming.html) documents device selection and execution-plan use; its [FAQ](https://tornadovm.readthedocs.io/en/latest/faq.html) explicitly states that a GPU is not required and that multi-core CPU execution requires a compatible driver/runtime. The docs' current version may move independently of this fork's 8.1.0 API, so use them as conceptual guidance and validate every API against the pinned fork source.
- The TornadoVM fork owns the experimental [`m3/cpu-gpu`](../m3/cpu-gpu/pom.xml) and [`m3/jdk-bulk-provider`](../m3/jdk-bulk-provider/pom.xml) trees. The M3JDK21 receiver owns its native implementation under [`src/jdk.m3.tornado`](https://github.com/hsoliwal/M3jdk21/tree/ba639bf560aeed2096bad28146d86bbcd2f2ee57/src/jdk.m3.tornado). Review it as donor/experiment material; do not silently conflate its interpreter/provider contract with TornadoVM's backend.
- The existing `m3/cpu-gpu` RV32IM experiment is a different workload: it runs many independent virtual CPU cores as GPU work-items. Its POM pins `tornado-api` `6.1.0-jdk21`, not this fork's `8.1.0`; it is not evidence that the 8.1 fork's CPU-device path is qualified. Its `m3/jdk-bulk-provider` sibling also uses a JDK patch-module interface (`jdk.internal.vm.parallel`). Treat both as separate donor experiments and require an explicit API/runtime migration proof before reuse.

- Synexia owns recipes, source seals, fixtures and transformation evidence. The TornadoVM fork owns its API/runtime/backend. M3JDK21 owns the receiving product and its product-level tests.

Pin exact API, runtime, compiler, driver and device versions together. The historical M3JDK21 optional runtime lane at Tornado 7.2.0 is not an acceptable implicit runtime for the fork's 8.1 API. Do not build or qualify mismatched API/runtime pairs.

## 3. First workload: primitive-array range transform

Start with a simple deterministic integer transform over primitive arrays. Choose a domain whose normal test values cannot overflow; separately test the specified overflow semantics. Keep the ordinary Java oracle independent from Tornado task graph code.

Run exactly the same fixtures through:
1. ordinary Java loop;
2. `TaskGraph.host()` as the serial task-graph control;
3. a real TornadoVM OpenCL CPU device;
4. optionally, a GPU backend after CPU-device correctness passes.

The test must establish genuine device execution, not merely successful graph construction. Record selected backend, OpenCL platform/device, driver and compiler information in the test receipt. If no CPU OpenCL device is discovered, mark that platform `NOT_AVAILABLE`; never substitute serial host execution and report parallel CPU success.

### Frozen contract checklist

- Empty, singleton, odd-sized, boundary-sized and large arrays.
- Non-aliasing form: inputs unchanged, every output index written exactly once.
- Aliasing: either reject it before execution or specify and test a safe in-place contract. Do not leave it accidental.
- Deterministic index coverage: no gaps, duplicate writes or out-of-bounds partitions.
- Repeated plan execution; host mutation between runs; explicit upload/download behavior.
- Result visibility only after the documented transfer/synchronization boundary.
- Integer overflow semantics, including boundary values.
- Task failure, cancellation and interruption semantics actually supported by the selected API/runtime.
- Plan close and native resource lifecycle.
- Separate execution plans and concurrent use; do not assume shared-plan thread safety without evidence.

Do not add reductions to the first leaf. A later reduction leaf must specify reduction order/tree, overflow and floating-point reproducibility separately.

## 4. Device discovery and platform evidence

A machine is qualified only when the actual OpenCL ICD and CPU device are identified. Record:

- OS and architecture;
- OpenCL ICD vendor and version;
- platform name/version;
- CPU device name/vendor/version;
- driver/runtime version;
- Tornado API/runtime/compiler version;
- compiler flags and relevant environment variables;
- selected device identity from the running application;
- exact commands, test logs and result checksums.

Qualify Linux and Windows independently. Do not infer Windows support from Linux results, or a CPU OpenCL device from the presence of a GPU driver or OpenCL headers. CUDA, GPU OpenCL and Metal are independent backend gates.

## 5. Performance gate

Only benchmark after correctness passes. Report:
- cold graph/plan creation and kernel compilation;
- warm repeated execution;
- host-to-device transfer;
- device-to-host transfer;
- synchronization;
- allocation and retained memory;
- total end-to-end latency.

Compare optimized ordinary Java and TornadoVM CPU device on the same machine, JDK, input and warm-up protocol. Report crossover sizes and repeated-execution amortization. Do not report kernel-only speedup as application speedup. Do not promote a device listing or a POM profile as performance evidence.

## 6. API and compatibility constraints

- Preserve TornadoVM's existing `TaskGraph`, `ImmutableTaskGraph`, `TornadoExecutionPlan`, transfer and provider contracts.
- Keep `TaskGraph.host()` semantics explicit: synchronous, caller-thread execution; `@Parallel` does not create host workers there.
- No silent fallback after partial execution or externally visible side effects.
- No automatic offload of arbitrary Streams, collectors, Strings, object graphs, JNI pointers or unverified callbacks.
- Do not introduce a new public M3 API before the leaf contract and receiver ownership are reviewed.
- Preserve exported JPMS packages and public/protected signatures; record API diff and compatibility results.
- Do not introduce a runtime dependency from `java.base` or HotSpot to the standalone TornadoVM fork.

## 7. Recipe-first intake and evidence

Any source change generated for this work must have:
- a canonical Synexia recipe and exact preimage/postimage seals;
- deterministic replay and idempotent second application;
- refusal on missing or drifted preimages;
- donor copyright/license attribution;
- focused compilation, lint, unit and integration tests;
- a separate M3JDK21 receiving change and receiving-side acceptance.

The receiving sequence remains subject to M3JDK21's own prerequisites; this plan does not authorize bypassing the String → arrays → collections → AST/compiler receiver order.

## 8. Acceptance matrix

| Gate | Required evidence | Status |
|---|---|---|
| API-only host control | Existing API-only acceptance tests, no runtime/driver loaded | Implemented in PR #31 |
| Java oracle | Independent implementation and full edge-case suite | Outstanding per workload |
| OpenCL CPU discovery | Real ICD/platform/CPU device identity on target OS | Prior Linux linked-image evidence exists; dedicated leaf/platform gate outstanding |
| OpenCL CPU correctness | Same fixture outputs as oracle, plus transfer/alias/lifecycle tests | Prior bounded receiver passed; dedicated leaf outstanding |
| Windows CPU device | Independent Windows device and test receipt | Outstanding |
| Linux CPU device | Independent Linux device and test receipt | Prior linked-image qualification passed; dedicated leaf outstanding |
| GPU backend | Separate device/kernel correctness and runtime evidence | Outstanding |
| Performance | Cold/warm and transfer-inclusive benchmark | Outstanding |
| Synexia recipe proof | Replay, refusal, fixed point and source custody | Required for generated changes |
| M3JDK21 receiver | Product build, tests, API/JPMS checks and receiver-order approval | Bounded optional-image receiver merged; further leaf and release gates outstanding |

A gate is PASS only with its own evidence. Use FAIL for an attempted test that failed and NOT_AVAILABLE when the required platform/device is absent. Never convert a skipped or unavailable backend into a pass.

## 9. Explicit non-goals

- No claim that API-only host execution is parallel.
- No new worker-pool backend without measured justification.
- No arbitrary Java object graph or Stream offload.
- No implicit device fallback or unreported CPU emulation.
- No accelerator parity, speedup, cross-platform or JDK release claim without the corresponding evidence.
