<a href="https://jesse.glass"><img src="assets/header.svg" width="100%" alt="Jesse Glass. Opaque systems made transparent. AI systems engineer (PhD), founder of Glass Digital LLC."></a>

<p align="center">
  <a href="https://jesse.glass"><img src="https://img.shields.io/badge/Website-jesse.glass-0969da?style=for-the-badge" alt="Website: jesse.glass"></a>
  <a href="https://github.com/huggingface/candle/pulls?q=is%3Apr+author%3ADrJesseGlass"><img src="https://img.shields.io/github/issues-search?query=repo%3Ahuggingface%2Fcandle%20is%3Apr%20is%3Amerged%20author%3ADrJesseGlass&label=Candle%20PRs%20merged&logo=huggingface&color=ffd21e&style=for-the-badge" alt="My merged pull requests in Hugging Face Candle"></a>
  <a href="https://drjesseglass.github.io/contribution-impact-ranking/"><img src="https://img.shields.io/badge/Candle-review_order-1a7f37?style=for-the-badge" alt="Candle's open pull requests in review order, updated daily"></a>
</p>

### What I do

- **I make machine learning faster in Rust.** I contribute to [Candle](https://github.com/huggingface/candle), Hugging Face's ML framework for Rust: faster text generation on GPUs, CPUs and in the browser, and fixes to the math underneath it.
- **I help maintainers decide what to review next.** [contribution-impact-ranking](https://github.com/DrJesseGlass/contribution-impact-ranking) puts Candle's open pull requests [in review order](https://drjesseglass.github.io/contribution-impact-ranking/) every day, by risk, value and the time a review takes.
- **I build software for clinical drug development** through Glass Digital LLC, on public trial-registry and payment data.
- **I study what works in schools and government:** which reading curricula raise results once easier tests and family income are accounted for, and where public money goes.
- **I prove the claims that matter.** My research and product models carry proofs checked in Lean.

<img src="assets/stats.svg" width="100%" alt="12 pull requests merged upstream, 9 of them in Hugging Face Candle. 2 to 5 times faster GPU decoding from a merged Candle KV cache. 504 open Candle pull requests ranked daily. 380 theorems checked in Lean, none resting on sorry.">

### What the work looks like

<img src="assets/work.svg" width="100%" alt="Three animated panels. Drug development: compounds move through phase 1, 2 and 3, and most stop before approval. Open-source review: Candle's open pull requests drop into fast, standard and careful lanes. Proofs in Lean 4: lake build checks 380 theorems across three projects, with no uses of sorry.">

### Focus areas

| Area | What I'm working on |
|---|---|
| **[Clinical Drug Development](https://jesse.glass/areas/drug-development)** | Research on public trial-registry and payment data, and the products built on it |
| **[Open Source Coordination](https://jesse.glass/areas/open-source)** | Ranking open pull requests by reach, value and risk, so maintainers review what matters first |
| **[Education Policy](https://jesse.glass/areas/education-policy)** | Assessing reading curricula, with state results anchored to NAEP and adjusted for affluence |
| **[ML Engineering](https://jesse.glass/areas/ml-engineering)** | Candle performance and numerics: KV cache, CPU and WebAssembly inference, exact loss functions |
| **[ML Research](https://jesse.glass/areas/ml-research)** | Classification under uncertainty, structured prediction and set models, with the main claims proved in Lean |
| **[Verifiable Web Security](https://jesse.glass/areas/verifiable-security)** | [ic-git](https://github.com/DrJesseGlass/ic-git) and [ic-vote](https://github.com/DrJesseGlass/ic-vote): web apps whose users can check the code serving them |
| **[Government Accountability](https://jesse.glass/areas/government)** | Sabermetrics for local government: spending, taxes, outcomes and votes |
| **[Hardware](https://jesse.glass/areas/hardware)** | An ESP32 lip-seal sensor with firmware in Rust |
| **[Workflows](https://jesse.glass/areas/workflows)** | Lean 4 proofs and Z3 checks inside working code |

### Merged in Candle

| Pull request | What changed, in plain words |
|---|---|
| [#3143](https://github.com/huggingface/candle/pull/3143) | Text generation on GPUs runs 2–5× faster: the model's memory of earlier tokens grows by appending instead of rewriting |
| [#3254](https://github.com/huggingface/candle/pull/3254) | Attention on the CPU skips work a causal model never needs: Qwen3-0.6B generates 40% more tokens a second, and SmolLM3-3B uses 41% less memory (Apple Silicon) |
| [#3159](https://github.com/huggingface/candle/pull/3159) | Qwen3-0.6B runs in the browser, quantized, on WebAssembly SIMD |
| [#3180](https://github.com/huggingface/candle/pull/3180) | SmolLM3, at full precision and quantized |
| [#3513](https://github.com/huggingface/candle/pull/3513) | The three CPU flash-attention kernels share one dot product and one online softmax |
| [#4138](https://github.com/huggingface/candle/pull/4138) | CI no longer restores build caches compiled for a different CPU model |

Also merged: Candle [#3228](https://github.com/huggingface/candle/pull/3228), [#4135](https://github.com/huggingface/candle/pull/4135) and [#4137](https://github.com/huggingface/candle/pull/4137) (maintenance), [dfinity/icp-js-core#1152](https://github.com/dfinity/icp-js-core/pull/1152), and [usergeek/canistergeek_ic_rust#3](https://github.com/usergeek/canistergeek_ic_rust/pull/3) and [#4](https://github.com/usergeek/canistergeek_ic_rust/pull/4).

### In review

| Pull request | What it does |
|---|---|
| [#3682](https://github.com/huggingface/candle/pull/3682) | Qwen3-0.6B in the browser decodes 3.5× faster, from 9 to 32 tokens a second (M1, Chrome) |
| [#3684](https://github.com/huggingface/candle/pull/3684) | The same model in the browser takes 63% less memory, at the same speed |
| [#3723](https://github.com/huggingface/candle/pull/3723) | Prompt processing up to 1.9× faster on ARM servers (Graviton2) |
| [#4206](https://github.com/huggingface/candle/pull/4206) | Cross-entropy no longer reads zero loss on confident tokens in bf16 |
| [#4207](https://github.com/huggingface/candle/pull/4207) | RmsNorm no longer silently drops gradients |
| [#4205](https://github.com/huggingface/candle/pull/4205) | Exact log(1 + x) and exp(x) − 1 near zero |

[All my Candle pull requests](https://github.com/huggingface/candle/pulls?q=is%3Apr+author%3ADrJesseGlass)

<details>
<summary><b>For engineers: how the work is checked</b></summary>

<br>

- **Performance PRs give before-and-after numbers on named hardware:** tokens a second and resident memory, on a MacBook Air (Apple Silicon), Graviton2, or an NVIDIA GB10.
- **Correctness fixes add tests that fail on main**, and run them on CPU, CUDA and Metal, in f32 and bf16.
- **Proofs pin the Lean toolchain and Mathlib.** In the research projects an axioms check fails the build if any theorem rests on `sorry`; in the trial enrollment model, golden test vectors tie the proved model to the code that ships.

</details>

### Tools

<p>
  <img src="https://img.shields.io/badge/Rust-000000?style=flat-square&logo=rust&logoColor=white" alt="Rust">
  <img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript">
  <img src="https://img.shields.io/badge/React-087EA4?style=flat-square&logo=react&logoColor=white" alt="React">
  <img src="https://img.shields.io/badge/WebAssembly-654FF0?style=flat-square&logo=webassembly&logoColor=white" alt="WebAssembly">
  <img src="https://img.shields.io/badge/CUDA-76B900?style=flat-square&logo=nvidia&logoColor=white" alt="CUDA">
  <img src="https://img.shields.io/badge/Lean_4-1f2328?style=flat-square" alt="Lean 4">
  <img src="https://img.shields.io/badge/Terraform-7B42BC?style=flat-square&logo=terraform&logoColor=white" alt="Terraform">
  <img src="https://img.shields.io/badge/Internet_Computer-29ABE2?style=flat-square&logo=internetcomputer&logoColor=white" alt="Internet Computer">
  <img src="https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white" alt="GitHub Actions">
</p>

### Get in touch

For open-source performance work, clinical trial data, or education research, open an issue on any of my public repositories, or reach me through [jesse.glass](https://jesse.glass).
