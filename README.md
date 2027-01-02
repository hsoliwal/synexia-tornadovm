## M3 direction in this fork

**New to this checkout?** See the [source exploration and build/test cheat sheet](docs/fork-exploration-guide.md).

M3 is based on the idea that shared immutable structure and indexed metadata can
provide a basis for reusable computation. The programme starts with M3 String,
regex, and precompute in M3JDK21, then collections and SWT/Eclipse integration.

This TornadoVM fork is the source fork for M3JDK21’s parallel task API. M3JDK21 owns the delivered SDK and runtime; Synexia owns the canonical transformation recipes and their execution evidence. The API retains its existing Tornado module and package identities. M3 remains CPU-first; preparation, transfer, synchronization, and memory costs determine where acceleration is useful.

**Use the parallel API:** [Host execution and runtime compatibility](docs/PARALLEL_API.md) documents `TaskGraph.host(name)`, which executes ordinary Java tasks through the existing task graph and execution-plan API using the API module alone.

**Try the fork additions:** [RISC-V engine guide and CPU-oracle cheat sheet](docs/fork-experiments.md) compares the two engines and walks through a small plain-Java guest program.

**Explore the idea:** [M3 technical design paper](https://github.com/hsoliwal/M3jdk21/blob/master/m3/papers/M3_SHARED_STRUCTURE_AND_REUSABLE_COMPUTATION.md) ·
[Programme goals and roadmap](https://github.com/hsoliwal/M3jdk21#project-goals-and-plan).
The paper explains the proposed architecture, cost tradeoffs, and evaluation plan.
Readers are invited to examine the work and contribute representative workloads.

This section describes the direction of the hsoliwal fork. Upstream documentation
follows below; upstream authorship, licenses, and project identity remain intact.

## Working on this fork

This repository is a fork of [beehive-lab/TornadoVM](https://github.com/beehive-lab/TornadoVM).
Start with the [build and run guide](BUILD_AND_RUN.md) for the current JDK profiles,
backend selection, generated SDK/argfile paths and focused tests.
[Contributing](CONTRIBUTING.md) distinguishes fork PRs from upstream submissions.
The [component guide](docs/COMPONENT_GUIDE.md), [host/device lifecycle](docs/HOST_DEVICE_LIFECYCLE.md)
and [coverage inventory](docs/COMPONENT_INVENTORY.md) map the current modules,
package identities and remaining semantic-review gaps.
The badges, release links and performance examples below describe upstream
artifacts; qualify this fork's exact commit on the intended JDK and device before
making compatibility or speed claims.

<!-- fork-homepage-guide:begin -->
## Fork quickstart: choose the question you want to answer

TornadoVM supplies Java-to-device compilation, task graphs and backend execution.
This fork supplies M3JDK21’s parallel API, explicit API-only host execution, source-navigation guides, and M3 CPU-model experiments. Its checked-in
[independent RV32IM engine](m3/cpu-gpu/README.md) and
[tiered RV32IMAC engine](synexia-cpu-model/README.md) are distinct experiments,
with separate state models and test requirements. Neither name implies a complete
Linux machine, universal GPU support or an established acceleration benefit.

### Key concepts

| Term | Practical meaning |
| --- | --- |
| Kernel | The Java computation selected for device compilation |
| TaskGraph | Named tasks plus explicit host/device transfer intentions |
| Snapshot / execution plan | The captured graph and the runtime object used to execute it |
| Backend / device | Code-generation/runtime route, such as OpenCL or CUDA, and the actual selected hardware |
| CPU oracle | An independently inspectable reference for guest execution; it does not establish GPU parity |
| Instruction budget | The maximum guest work per virtual core in one slice; yielding is different from halting |

### Smallest fork experiment: no GPU or SDK

The independent RV32IM lane has a four-file, plain-Java path. With Git, a POSIX-like
shell, `mktemp` and JDK 21, run from the checkout root:

```sh
git clone https://github.com/hsoliwal/synexia-tornadovm.git
cd synexia-tornadovm
export M3_DEMO_JDK=/absolute/path/to/jdk-21
M3_DEMO_CLASSES=$(mktemp -d)
"$M3_DEMO_JDK/bin/javac" --release 21 -Xlint:all -Werror \
  -d "$M3_DEMO_CLASSES" \
  m3/cpu-gpu/src/main/java/com/synexia/m3/cpugpu/Rv32i.java \
  m3/cpu-gpu/src/main/java/com/synexia/m3/cpugpu/Rv32iBatch.java \
  m3/cpu-gpu/src/main/java/com/synexia/m3/cpugpu/Rv32iAssembler.java \
  m3/cpu-gpu/src/main/java/com/synexia/m3/cpugpu/CpuRv32iEngine.java && \
"$M3_DEMO_JDK/bin/jshell" --class-path "$M3_DEMO_CLASSES"
```

Paste in JShell after compilation succeeds:

```java
import com.synexia.m3.cpugpu.*;
var batch = new Rv32iBatch(1, 256);
batch.loadWordsAllCores(0, Rv32iAssembler.addi(10, 1, 5), Rv32iAssembler.halt());
batch.setRegister(0, 1, 7);
batch.setProgramCounter(0, 0);
new CpuRv32iEngine().runSlice(batch, 8);
System.out.println(batch.status(0) == Rv32i.STATUS_HALTED); // expected: true
System.out.println(batch.exitCode(0));                    // expected: 12
```

The guest computes `a0 = x1 + 5`, then uses the experiment's custom halt
instruction. This is a source-derived expectation; the documentation update did
not execute it. The CPU oracle visits virtual cores sequentially. Continue with
the [two-engine walkthrough](docs/fork-experiments.md) for traps, slice budgets,
independent state, device differential tests and the pinned optional JDK adapter.

### Build and test cheat sheet

| Goal | Command from the root | Boundary |
| --- | --- | --- |
| Identify source | `git rev-parse HEAD` | Keep it with JDK/OS/device details |
| Build an OpenCL SDK | `make jdk21 BACKEND=opencl` | Needs JDK 21, Python/Make/native tools, downloads and an OpenCL runtime; see prerequisites first |
| Select generated SDK | `source setvars.sh` then `tornado --devices` | `setvars.sh` is generated by a successful build; enumeration is not a kernel test |
| Try a Java kernel | `make example` | After SDK setup; uses the checked-in VectorAddInt example |
| Inspect reflection tests | `make test-reflection JDK=jdk21` | Dependency-staged no-GPU route, not device qualification |
| Test independent RV32IM | `mvn -f m3/cpu-gpu/pom.xml test` | JDK 21, Maven and its pinned dependencies; GPU tests default off |

For JDK 22 or newer, the root build's `jdk22plus` profile compiles with release
22; selecting a profile does not switch your installed JDK. The standalone
RV32IM module has its own pinned Tornado API dependency. Follow
[BUILD_AND_RUN.md](BUILD_AND_RUN.md) for the supported commands at this checkout,
SDK paths, argfiles, prerequisites and test selection rather than mixing profiles.

**Read the result correctly:** source custody, compilation, CPU behavior, device
parity and measured speed are separate evidence. Include preparation, transfers,
synchronization and retained memory in performance comparisons. A Maven install
with tests skipped proves no test pass. Use the [component map](docs/COMPONENT_GUIDE.md),
[host/device lifecycle](docs/HOST_DEVICE_LIFECYCLE.md) and
[coverage inventory](docs/COMPONENT_INVENTORY.md) for deeper investigation.

<!-- fork-homepage-guide:end -->

---

<img src="etc/tornadovm-logo.png" alt="TornadoVM logo" align="left" width="350">


--- 

## Write Java. Run on GPUs. Fast.

TornadoVM is a GPU programming framework for Java that works with JDK 21+ (currently JDK 21-27). It JIT-compiles Java bytecode into **NVIDIA CUDA, AMD HIP, OpenCL C, and Apple Metal (MSL)** at runtime, so your existing Java code runs on **NVIDIA GPUs (via CUDA)**, **AMD GPUs (via HIP, experimental)**, Intel, and Apple Silicon GPUs, integrated GPUs, and multi-core CPUs. 

[![Build & Test](https://github.com/beehive-lab/TornadoVM/actions/workflows/build-test.yml/badge.svg)](https://github.com/beehive-lab/TornadoVM/actions/workflows/build-test.yml)
[![Tornado API](https://img.shields.io/maven-central/v/io.github.beehive-lab/tornado-api?logo=apache-maven&color=blue&label=Tornado%20API)](https://central.sonatype.com/artifact/io.github.beehive-lab/tornado-api)
[![Install with SDKMAN!](https://img.shields.io/badge/Install%20with-SDKMAN!-2c7a7b?logo=sdkman&logoColor=white)](https://sdkman.io/sdks/tornadovm/)
[![Docs](https://img.shields.io/badge/docs-readthedocs-blue)](https://tornadovm.readthedocs.io/en/latest/)
[![Slack](https://img.shields.io/badge/chat-Slack-4A154B?logo=slack)](https://join.slack.com/t/tornadovmcommunity/shared_invite/zt-3ai2wyqva-bKz~cQRFlaJ~ZnPrbkwIEw)

**Latest release:** TornadoVM 8.3.1 (JDK 21 - JDK 27) — native **NVIDIA library integration** (cuBLAS / cuFFT / cuDNN) and Tensor Core intrinsics, plus a native **Apple Metal backend** for Apple Silicon. [Changelog](https://tornadovm.readthedocs.io/en/latest/CHANGELOG.html) · [Website](https://www.tornadovm.org) · [Documentation](https://tornadovm.readthedocs.io/en/latest/)


---

## This is the whole programming model

Write the kernel in Java with the same thread-indexing model you'd use in CUDA — then build a task graph and execute. TornadoVM JIT-compiles the bytecode to a GPU kernel at runtime and manages all host↔device data transfers for you. On NVIDIA GPUs that kernel is emitted as **CUDA PTX** and compiled through NVRTC to a native cubin.

<table>
<tr>
<th>Java + TornadoVM (Kernel API)</th>
<th>The same kernel in CUDA C</th>
</tr>
<tr>
<td>

```java
void mxv(KernelContext ctx,
         FloatArray m,
         FloatArray v,
         FloatArray out,
         int rows, int cols) {
  int i = ctx.globalIdx;
  if (i < rows) {
    float sum = 0f;
    for (int j=0; j<cols; j++)
      sum += m.get(i*cols+j)*v.get(j);
    out.set(i, sum);
  }
}

// TornadoVM auto-manages device
// memory + kernel dispatch via a
// TaskGraph — no host plumbing,
// runs unchanged on all 4 backends.
```

</td>
<td>

```c
__global__ void mxv(
    const float *m,
    const float *v,
    float *out,
    int rows, int cols) {
  int i = blockIdx.x*blockDim.x
        + threadIdx.x;
  if (i < rows) {
    float sum = 0.f;
    for (int j=0; j<cols; j++)
      sum += m[i*cols+j]*v[j];
    out[i] = sum;
  }
}

// ...and on the host you STILL write:
//   cudaMalloc/cudaMemcpy per buffer
//   grid/block dims, launch, sync
//   cudaMemcpy back, then cudaFree
//   nvcc build + per-GPU binaries
//   + a rewrite for non-NVIDIA GPUs
```

</td>
</tr>
</table>



<details>
<summary><h2>…and the host side — wrap data, map a thread grid, execute (click to expand)</h2></summary>

```java
// TornadoVM off-heap arrays (flat, row-major)
FloatArray m   = new FloatArray(rows * cols);
FloatArray v   = new FloatArray(cols);
FloatArray out = new FloatArray(rows);
// ...fill m and v...

KernelContext ctx  = new KernelContext();
WorkerGrid worker  = new WorkerGrid1D(rows);
GridScheduler grid = new GridScheduler("compute.mxv", worker);

TaskGraph tg = new TaskGraph("compute")
    .transferToDevice(DataTransferMode.FIRST_EXECUTION, m, v)
    .task("mxv", Kernels::mxv, ctx, m, v, out, rows, cols)
    .transferToHost(DataTransferMode.EVERY_EXECUTION, out);

try (TornadoExecutionPlan plan = new TornadoExecutionPlan(tg.snapshot())) {
    plan.withGridScheduler(grid).execute();   // JIT-compiled to your GPU
}
```

</details>

`KernelContext` gives you the full GPU programming model — global/local thread IDs, local memory, and barriers, the same semantics as CUDA/OpenCL/SYCL — while TornadoVM handles memory management and runs the *identical* code across all four backends. Don't need that control? Drop `KernelContext` and just annotate the loop with `@Parallel` — TornadoVM infers the thread mapping for you. Both styles combine in the same `TaskGraph`. [Programming guide →](https://tornadovm.readthedocs.io/en/latest/programming.html)


---

## 🟩 The NVIDIA ecosystem, native to Java

On NVIDIA hardware, TornadoVM is more than a PTX code generator — it's an open-source on-ramp to the whole CUDA software stack, callable from the same `TaskGraph` you already use. Generated kernels and native library calls **share TornadoVM-managed device buffers on one CUDA stream**, so a JIT-compiled kernel can feed a cuBLAS call and consume its output with no extra copies and no host synchronization.

| Capability | What it gives Java developers |
|---|---|
| **CUDA backend** | Java bytecode → Graal IR → **CUDA PTX → NVRTC → cubin**, JIT-compiled and specialized to your data sizes and GPU at runtime. |
| **cuBLAS / cuBLASLt** library tasks | SGEMV, SGEMM, strided-batched, TF32 and FP16 GemmEx on Tensor Cores, and cuBLASLt with plan caching and fused `BIAS` / `GELU_BIAS` epilogues — one library task replaces a GEMM plus a separate activation kernel. |
| **cuFFT** library tasks | C2C, R2C / C2R, and Z2Z transforms (1D and 2D) with capture-safe plan caching; FFT-filter pipelines mix with JIT kernels in one graph. |
| **cuDNN** library tasks | Deep-learning primitives through the cuDNN graph API, including fused scaled-dot-product (flash) attention via cudnn-frontend. |
| **Tensor Core MMA intrinsics** | `mma.sync` exposed through `KernelContext` (`mmaLoadA/B`, `mma`, `mmaStore`) — FP16 (`m16n8k16` → FP32) and INT8 (`m16n8k32` → INT32), with swizzled shared-memory staging. Not a binding: real CUDA generated from Java. |
| **CUDA Graphs** | `executionPlan.withCUDAGraph()` records kernels, library calls, and transfers into a captured graph and replays them with a single `cuGraphLaunch`. |

Mixing your own kernels with NVIDIA's tuned libraries looks like this:

```java
TaskGraph tg = new TaskGraph("hybrid")
    .transferToDevice(DataTransferMode.EVERY_EXECUTION, matrix, vector)
    .task("preprocess", MyKernels::preprocess, matrix)              // JIT-compiled Java kernel
    .libraryTask("gemv", CuBlas::cublasSgemv,                       // native cuBLAS call
            CUBLAS_OP_T, m, n, alpha, matrix, lda, vector, incx, beta, output, incy)
    .task("postprocess", MyKernels::activate, output)              // JIT-compiled Java kernel
    .transferToHost(DataTransferMode.EVERY_EXECUTION, output);

try (TornadoExecutionPlan plan = new TornadoExecutionPlan(tg.snapshot())) {
    plan.withCUDAGraph().execute();   // captured once, replayed each iteration
}
```

Library bindings are discovered via Java `ServiceLoader` — implement `TornadoLibraryProvider`, bind the calls through `java.lang.foreign` (a JNI module only if the library genuinely needs compiled C/C++), and any native library joins the graph with no core runtime changes. All library modules (cuBLAS, cuFFT, cuDNN, cuSPARSE, cuRAND, cuDF, CUTLASS, cuVS, NCCL, CLBlast, Apple MLX) live in [`tornado-native-libs/`](tornado-native-libs/README.md), with the [hybrid API guide](tornado-native-libs/HYBRID_API_GUIDE.md). TornadoVM is a member of the **NVIDIA Inception Program** and has presented this work at **NVIDIA GTC**. [Hybrid API guide →](https://tornadovm.readthedocs.io/en/latest/)


---

## Fast start-up: Project Leyden and GraalVM native image

TornadoVM's compiler, TC is writen in modern Java, so
applications can use a **Project Leyden AOT cache** (JDK 25+), **AppCDS**, or be built into a
**GraalVM native image** (GraalVM for JDK 25+). Saxpy on an RTX 4090 starts in about 0.3 s from
an AOT cache or as a native image with only the CUDA backend loaded, instead of 0.6 s.

```bash
tornado --aotCache app.aot --classpath app.jar com.example.Main   # Leyden: the first run writes the cache
tornado-native-image -cp app.jar -o app com.example.Main          # GraalVM native image: ./app
```

Commands, JDK requirements and measurements: [LEYDEN_GRAALVM_NATIVE_IMAGE.md](LEYDEN_GRAALVM_NATIVE_IMAGE.md).

---

## What people build with it

| Project | What it shows |
|---|---|
| 🦙 [**jitllm**](https://github.com/beehive-lab/jitllm) | LLM inference (Llama 3, Qwen 3, Mistral, Phi-3, Granite, DeepSeek distills) in pure Java — **117 tok/s on an RTX 5090**, official GPU engine for [LangChain4j](https://docs.langchain4j.dev/integrations/language-models/jitllm/) and [Quarkus](https://docs.quarkiverse.io/quarkus-langchain4j/dev/jitllm-chat-model.html) |
| 🔆 [**TornadoVM-Ray-Tracer**](https://github.com/Vinhixus/TornadoVM-Ray-Tracer) | Real-time ray tracing in Java, interactive frame rates on consumer GPUs |
| 📷 [**kfusion-tornadovm**](https://github.com/beehive-lab/kfusion-tornadovm) | KinectFusion 3D reconstruction — a full computer-vision pipeline on integrated and discrete GPUs |
| 📷 Gaia Mission (ESA) | High-performance algorithms for space exploration at the European Space Agency use TornadoVM |


TornadoVM is used to accelerate machine learning and deep learning, computer vision, physics simulations, financial applications, computational photography, and signal processing. Building something with TornadoVM? [Tell us](https://github.com/beehive-lab/TornadoVM/discussions) — we feature community projects.

<!-- TODO: add a "Used in production by" line once 2–3 adopters agree to be named -->

---

## ⚡ Quick start

### Prerequisites

- min **JDK 21** — `JAVA_HOME` must point to it
- GCC/G++ ≥ 13, plus the driver for your target (OpenCL runtime, CUDA Toolkit, ROCm for HIP, or macOS for Metal)
- For the NVIDIA library tasks (cuBLAS / cuFFT / cuDNN): the **CUDA Toolkit** with the corresponding libraries; for cuDF, RAPIDS libcudf (see `tornado-native-libs/tornado-cudf/README.md`); on systems with multiple toolkits, `/usr/local/cuda` (or `$CUDA_PATH`) is preferred

### Install via SDKMAN!

```bash
sdk install tornadovm
```

Pick a backend-specific build if you prefer a smaller install. Candidate versions are per-JDK (swap `jdk21` below for `jdk22plus` to install a build for that JDK line):

| Backend | SDKMAN! version | Targets |
|---|---|---|
| OpenCL *(default)* | `8.3.1-opencl` | NVIDIA / AMD / Intel GPUs, multi-core CPUs, FPGAs |
| CUDA | `8.3.1-cuda` | **NVIDIA GPUs (CUDA) — codegen, Tensor Cores, cuBLAS/cuFFT/cuDNN/cuDF library tasks** |
| Metal 🆕 | `8.3.1-metal` | Apple Silicon GPUs (M1–M4), natively via MSL |
| HIP | `8.3.1-hip` | AMD GPUs on Linux x64 (ROCm 7) |

Binaries are also on the [official website](https://www.tornadovm.org/downloads). For [Docker](https://github.com/beehive-lab/docker-tornado#docker-for-tornadovm) and [AWS (CPUs/GPUs)](https://tornadovm.readthedocs.io/en/latest/cloud.html) see the linked guides.

### Verify your devices

```bash
tornado --devices
```

### Run your first program

```bash
# Unix (Linux/macOS)
java @$TORNADOVM_HOME/tornado-argfile \
  -cp $TORNADOVM_HOME/share/java/tornado-misc/tornado-examples-8.3.1.jar \
  uk.ac.manchester.tornado.examples.compute.MatrixVectorRowMajor

# Windows 10+
java @%TORNADOVM_HOME%\tornado-argfile ^
  -cp %TORNADOVM_HOME%\share\java\tornado-misc\tornado-examples-8.3.1.jar ^
  uk.ac.manchester.tornado.examples.compute.MatrixVectorRowMajor
```

More examples — NBody, DFT, KMeans, matrix kernels, reductions: [tornado-examples](tornado-examples/src/main/java/uk/ac/manchester/tornado/examples)

---

## 📦 Use TornadoVM in your project

Maven Central coordinates are per-JDK — pin the `-jdk21` / `-jdk22plus` version matching the JDK you build with:

```xml
<dependencies>
  <dependency>
    <groupId>io.github.beehive-lab</groupId>
    <artifactId>tornado-api</artifactId>
    <version>8.3.1-jdk21</version>
  </dependency>
  <dependency>
    <groupId>io.github.beehive-lab</groupId>
    <artifactId>tornado-runtime</artifactId>
    <version>8.3.1-jdk21</version>
  </dependency>
  <!-- One or more backends: tornado-drivers-opencl, tornado-drivers-metal, tornado-drivers-cuda, tornado-drivers-hip -->
  <dependency>
    <groupId>io.github.beehive-lab</groupId>
    <artifactId>tornado-drivers-opencl</artifactId>
    <version>8.3.1-jdk21</version>
  </dependency>
</dependencies>
```

**No SDK needed.** Every backend binds its native library (OpenCL, Metal, CUDA driver, ROCm HIP runtime) through `java.lang.foreign`, so these jars are a complete runtime on the plain classpath. `tornado-drivers-opencl` and `tornado-drivers-metal` are on Maven Central from the release after 8.0.0; `tornado-drivers-hip` from the release after 8.2.0 (it needs ROCm installed, but not the TornadoVM SDK). The JVM flags:

- `--enable-native-access=ALL-UNNAMED`: silences the restricted-method warning.
- `--enable-preview`: `-jdk21` artifacts only.
- `-Dtornado.enabled.backends=opencl|metal|cuda|hip`: picks a backend when several are on the classpath.

Settings and code-cache dumps go to `$TORNADOVM_HOME` if set, otherwise `~/.tornadovm` (override with `-Dtornado.home=...`).

The same with [JBang](https://www.jbang.dev):

```java
//JAVA 25
//DEPS io.github.beehive-lab:tornado-runtime:8.3.1-jdk22plus
//DEPS io.github.beehive-lab:tornado-drivers-opencl:8.3.1-jdk22plus
//RUNTIME_OPTIONS --enable-native-access=ALL-UNNAMED
```

For `-jdk21` artifacts use `//JAVA 21` and add `//PREVIEW`.

---

## ❓ FAQ

<details>
<summary><b>How does TornadoVM relate to OpenJDK's Project Babylon / HAT?</b></summary>

[Project Babylon](https://openjdk.org/projects/babylon/) is OpenJDK's exploratory work on code reflection, with HAT (Heterogeneous Accelerator Toolkit) as a research vehicle for GPU programming. We think it validates the direction TornadoVM has pursued since 2018 — and the projects are complementary rather than competing. The practical difference today: **TornadoVM is usable now**, with three production backends (OpenCL, CUDA, Metal), a profiler, dynamic reconfiguration, Maven Central artifacts, and years of hardening across vendor hardware — and it runs on standard JDK 21/25 releases. We follow Babylon closely and expect the ecosystems to converge over time.
</details>

<details>
<summary><b>What can TornadoVM do on NVIDIA GPUs specifically?</b></summary>

On NVIDIA hardware TornadoVM JIT-compiles your Java kernels to **CUDA PTX** and compiles them through NVRTC to native cubins. On top of that, it integrates the NVIDIA software ecosystem directly into the `TaskGraph`: **cuBLAS / cuBLASLt** (including TF32 and FP16 GemmEx on Tensor Cores and fused epilogues), **cuFFT**, and **cuDNN** (including fused flash attention) are available as *library tasks* that share device buffers and a CUDA stream with your generated kernels. You can also target **Tensor Cores** directly from Java via `mma.sync` intrinsics (FP16 and INT8), and capture the whole pipeline into a **CUDA Graph** for single-launch replay. See [The NVIDIA ecosystem, native to Java](#-the-nvidia-ecosystem-native-to-java).
</details>

<details>
<summary><b>What's the licensing situation for commercial use?</b></summary>

All of TornadoVM — the API, runtime, compiler and drivers — is licensed under **Apache 2.0**, so it can be used freely in commercial and open-source applications. See [License](#license).
</details>

<details>
<summary><b>Does it replace my JVM?</b></summary>

No. TornadoVM is a plug-in to your existing OpenJDK or GraalVM installation. It complements the JVM with the ability to offload selected tasks to accelerators, handling device memory management and kernel orchestration. Everything else in your application runs on the JVM as normal.
</details>

<details>
<summary><b>Which hardware is supported?</b></summary>

Multi-core CPUs; dedicated GPUs from NVIDIA, AMD, and Intel; and integrated GPUs (Apple Silicon M1–M4, Intel HD Graphics, ARM Mali). Backends can be installed individually or together, and tasks can migrate between devices at runtime. NVIDIA GPUs can be driven either through the **CUDA** backend (with the library and Tensor Core features above) or through the OpenCL backend. AMD GPUs can be driven through the **HIP** backend (HIP C++ compiled by hipRTC; build from source with `make BACKEND=hip`) or through the OpenCL backend.
</details>

<details>
<summary><b>How fast is it?</b></summary>

It depends on the workload — data-parallel kernels with enough arithmetic intensity see order-of-magnitude speedups over sequential Java; see the [benchmarking guide](https://tornadovm.readthedocs.io/en/latest/benchmarking.html) and the [GPULlama3.java performance tables](https://github.com/beehive-lab/GPULlama3.java#-performance) for end-to-end numbers on real applications (e.g. **117 tok/s for Llama-3 inference on an RTX 5090**). For compute-bound linear algebra, the cuBLAS library tasks reach the tuned vendor throughput — including full FP16 Tensor Core rates — from Java.
</details>

---

## 🤝 Contributing & community

- 💬 Questions and ideas: [GitHub Discussions](https://github.com/beehive-lab/TornadoVM/discussions) or the [TornadoVM Slack](https://join.slack.com/t/tornadovmcommunity/shared_invite/zt-3ai2wyqva-bKz~cQRFlaJ~ZnPrbkwIEw)
- 🛠️ Building from source: [INSTALL_FROM_SOURCE.md](INSTALL_FROM_SOURCE.md)
- 📋 How to contribute: [CONTRIBUTING.md](CONTRIBUTING.md) · [`good first issue`](https://github.com/beehive-lab/TornadoVM/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)
- 🤖 Working with an AI coding agent? The repo ships a [TornadoVM developer skill](.claude/skills/tornadovm/SKILL.md) (build, test, debug workflows) for Claude.
- 🏛️ Academic & industrial collaborations: [contact us](https://www.tornadovm.org/contact-us)

---

## 📚 Resources & publications

Videos, presentations, and articles: [resources](https://tornadovm.readthedocs.io/en/latest/resources.html). Selected academic publications: [publications](https://tornadovm.readthedocs.io/en/latest/publications.html).

If you use **TornadoVM ≥ 0.2** in research, please cite:

```bibtex
@inproceedings{Fumero:DARHH:VEE:2019,
 author    = {Fumero, Juan and Papadimitriou, Michail and Zakkak, Foivos S. and
              Xekalaki, Maria and Clarkson, James and Kotselidis, Christos},
 title     = {{Dynamic Application Reconfiguration on Heterogeneous Hardware}},
 booktitle = {Proceedings of the 15th ACM SIGPLAN/SIGOPS International
              Conference on Virtual Execution Environments},
 series    = {VEE '19},
 year      = {2019},
 doi       = {10.1145/3313808.3313819},
 publisher = {Association for Computing Machinery}
}
```

For **Tornado 0.1** (initial release), cite [Clarkson et al., ManLang '18](https://doi.org/10.1145/3237009.3237016).

## License

TornadoVM is licensed under the [Apache License, Version 2.0](LICENSE). Third-party components and their licences, including code compiled into the native libraries, are listed at the end of [LICENSE](LICENSE).

## Acknowledgments

Partially funded by [Intel Corporation](https://www.intel.com/) and by EU & UKRI grants (most recent first): [AERO](https://aero-project.eu/) (101092850), [P2CODE](https://p2code-project.eu/) (101093069), [ENCRYPT](https://encrypt-project.eu) (101070670), [TANGO](https://tango-project.eu) (101070052), [ELEGANT](https://www.elegant-h2020.eu/) (957286), [E2Data](https://e2data.eu) (780245), [ACTiCLOUD](https://acticloud.eu) (732366); and EPSRC grants [PAMELA](http://apt.cs.manchester.ac.uk/projects/PAMELA/) (EP/K008730/1) and [AnyScale Apps](https://gow.epsrc.ukri.org/NGBOViewGrant.aspx?GrantRef=EP/L000725/1) (EP/L000725/1).

Meet the [team](https://www.tornadovm.org/about-us).
