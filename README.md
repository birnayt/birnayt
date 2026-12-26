### Hi, I'm Lucas Rodrigues · birnayt

Software engineer in Dublin. Building apps, tools, and contributing to open source.

<p>
  <samp><a href="https://birnayt.com/">blog</a> · <a href="https://birnayt.com/en/about/">about</a> · <a href="https://www.linkedin.com/in/lucasfrodriguesb/">linkedin</a> · <a href="https://orcid.org/0009-0006-5816-4771">orcid</a> · <a href="https://github.com/sponsors/birnayt">sponsor</a> · <a href="https://buymeacoffee.com/birnayt">coffee</a> · <a href="mailto:apps@birnayt.com">apps@birnayt.com</a></samp>
</p>

<p align="left">
  <a href="https://github.com/search?q=author%3Abirnayt+is%3Apr+is%3Amerged+is%3Apublic+-user%3Abirnayt&type=pullrequests"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/stats-blue-dark.svg"><img align="center" height="168" alt="Public open-source contribution statistics" src="./assets/stats-blue-light.svg"></picture></a>&nbsp;&nbsp;<a href="https://github.com/search?q=author%3Abirnayt+is%3Apr+is%3Amerged+is%3Apublic+-user%3Abirnayt&type=pullrequests"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/languages-dark.svg"><img align="center" height="168" alt="PR counts by upstream repository primary language" src="./assets/languages-light.svg"></picture></a>
</p>

### Selected work

- **[fpcert](https://github.com/birnayt/fpcert)** · Apache-2.0 floating-point counterexample finder and differential verifier for compiled PTX, Triton MLIR, and LLVM IR. [Write-up](https://birnayt.com/en/posts/fpcert-gpu-ir-verifier/).
- **[Pipa Desk](https://pipadesk.com/)** · Native remote access to macOS from iPhone and iPad.


### Independent research

Reproducible benchmarks and audits, not clinical recommendations.

- **[scFM vs CXCL13 LOCO benchmark](https://github.com/birnayt/scfm-io-loco-benchmark)** · Strict inductive donor-level LOCO benchmark of four open-weight single-cell foundation models (`scGPT`, `Geneformer V2`, `TranscriptFormer`; 51M to 368M params) vs single-gene `CXCL13` across 1.25M clinical immunotherapy single cells plus four-regime leakage ablation. [Archive DOI](https://doi.org/10.5281/zenodo.25661831) · [Write-up](https://birnayt.com/en/posts/scfm-vs-cxcl13-loco-benchmark/).
- **[sc-audit](https://github.com/birnayt/sc-audit)** · MIT Python CLI and 40-cohort clinical single-cell RNA-seq integrity, biological consistency, and AUROC split-leakage audit (2.5M cells across CELLxGENE and GEO). [Archive DOI](https://doi.org/10.5281/zenodo.25582310) · [Write-up](https://birnayt.com/en/posts/sc-audit-40-cohorts/).
- **[RNase L x HLA-I audit](https://github.com/birnayt/rnasel-hlai-audit)** · Two-stage RNA and HLA-I immunopeptidomics audit of RNase L chimeric junctions across Illumina, Nanopore Direct RNA, and four human MS cohorts (0 validated hits, < 0.044% pooled upper bound). [Archive DOI](https://doi.org/10.5281/zenodo.25582314) · [Write-up](https://birnayt.com/en/posts/rnasel-hlai-proteogenomics-audit/).
- **[IO scRNA LOCO benchmark](https://github.com/birnayt/io-sc-loco-benchmark)** · Donor-level benchmarking of immunotherapy response signatures across independent public single-cell cohorts. [Archive DOI](https://doi.org/10.5281/zenodo.25548308).
- **[MC38 scRNA IO audit](https://github.com/birnayt/mc38-scrna-io-audit)** · Observational audit of MC38 identity in public single-cell immuno-oncology data. [Archive DOI](https://doi.org/10.5281/zenodo.25575724).
- **[ERFAD structural audit](https://github.com/birnayt/erfad-structural-audit)** · Computational structural analysis of ERFAD, intended to generate hypotheses, not establish biological mechanisms. [Archive DOI](https://doi.org/10.5281/zenodo.25575661).

All six archives carry permanent Zenodo DOIs; they are open research archives, not peer-reviewed journal publications.

### Featured contributions

Selected merged fixes for numerical reliability and scientific computing.

<!-- CONTRIBUTIONS:START -->
<p align="left"><a href="https://github.com/Lokathor/wide/pull/417"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/featured-lokathor-wide-417-v2-dark.svg"><img width="640" align="center" alt="Lokathor/wide #417: Correct subnormal logarithms across six SIMD backends." src="./assets/featured-lokathor-wide-417-v2-light.svg"></picture></a></p>
<p align="left"><a href="https://github.com/bitshifter/glam-rs/pull/928"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/featured-bitshifter-glam-rs-928-v2-dark.svg"><img width="640" align="center" alt="bitshifter/glam-rs #928: Prevent overflow and underflow in vector angle calculations." src="./assets/featured-bitshifter-glam-rs-928-v2-light.svg"></picture></a></p>
<p align="left"><a href="https://github.com/openevidence/isocline/pull/6"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/featured-openevidence-isocline-6-v2-dark.svg"><img width="640" align="center" alt="openevidence/isocline #6: Exclude saturated rows from residual kurtosis and its reference." src="./assets/featured-openevidence-isocline-6-v2-light.svg"></picture></a></p>
<!-- CONTRIBUTIONS:END -->

Selected additional merged numerical fixes:

- **[wide #415](https://github.com/Lokathor/wide/pull/415)** · Prevent premature overflow in sinh and cosh across six SIMD backends.
- **[glam-rs #926](https://github.com/bitshifter/glam-rs/pull/926)** · Clamp the acos approximation input to prevent spurious NaNs.
- **[SEPTUM #3](https://github.com/openevidence/septum/pull/3)** · Center moment accumulation to avoid catastrophic cancellation in covariance.
- **[Cupella #3](https://github.com/openevidence/cupella/pull/3)** · Stabilize MaxLFQ scale pinning with log2sumexp.

In review (open and not merged as of 2026-12-23): [oneDNN #6896](https://github.com/uxlfoundation/oneDNN/pull/6896) (AVX-512 gelu_erf, reviewer-approved), [TensorRT-LLM #24462](https://github.com/NVIDIA/TensorRT-LLM/pull/24462) (Blackwell NVFP4, reviewer-approved), [TransformerEngine #4180](https://github.com/NVIDIA/TransformerEngine/pull/4180) (LSE NaN), [FlashInfer #11234](https://github.com/flashinfer-ai/flashinfer/pull/11234) (Mamba softplus), [vLLM #76940](https://github.com/vllm-project/vllm/pull/76940) (FP8 quant), [SGLang #60334](https://github.com/sgl-project/sglang/pull/60334) / [#60620](https://github.com/sgl-project/sglang/pull/60620), [FBGEMM #7088](https://github.com/pytorch/FBGEMM/pull/7088) (BF16), [DeepGEMM #593](https://github.com/deepseek-ai/DeepGEMM/pull/593) (sqrt_softplus), [ONNX Runtime #34591](https://github.com/microsoft/onnxruntime/pull/34591) (tanh), [llama.cpp #34819](https://github.com/ggml-org/llama.cpp/pull/34819) (expm1), [Candle #4269](https://github.com/huggingface/candle/pull/4269) (layer norm), [vLLM #75198](https://github.com/vllm-project/vllm/pull/75198) (NVFP4).

Most recently merged pull requests (one per repository):

<!-- RECENT_PRS:START -->
| Project | Pull request | Merged (UTC) |
| :--- | :--- | :--- |
| [wide #417](https://github.com/Lokathor/wide/pull/417) | Fix subnormal handling in ln, log2, and log10 | 2026-12-23 |
| [fulcrum #13](https://github.com/openevidence/fulcrum/pull/13) | Avoid RuntimeWarning on zero-support leaves in compute_heat_trace_weights | 2026-12-22 |
| [panbiota #11](https://github.com/openevidence/panbiota/pull/11) | Forward sample_key in pb.pp and block in pb.de | 2026-12-22 |
| [orrery #5](https://github.com/openevidence/orrery/pull/5) | fix(analysis): use scale-free Welch df, centered variance, and zero-variance handling i… | 2026-12-22 |
| [solvus #11](https://github.com/openevidence/solvus/pull/11) | Optimize _profile_sigma_seg_alphas via total-CN collapse and 64-segment chunks | 2026-12-21 |
| [cupella #15](https://github.com/openevidence/cupella/pull/15) | fix(design): reject float and bool Categorical run_id categories | 2026-12-21 |
<!-- RECENT_PRS:END -->

<samp>[All merged public PRs →](https://github.com/search?q=author%3Abirnayt+is%3Apr+is%3Amerged+is%3Apublic+-user%3Abirnayt&type=pullrequests)</samp>

### Writing

<!-- WRITING:START -->
- <samp>2026-12-26</samp> · [Four single-cell foundation models (51M to 368M params) vs one gene (CXCL13) under strict LOCO](https://birnayt.com/en/posts/scfm-vs-cxcl13-loco-benchmark/)
- <samp>2026-12-23</samp> · [What broke when I audited 40 public clinical single-cell cohorts (2.5M cells)](https://birnayt.com/en/posts/sc-audit-40-cohorts/)
- <samp>2026-12-23</samp> · [When the RNA signal replicates 170x, but HLA-I mass spectrometry finds zero: six proteogenomic traps](https://birnayt.com/en/posts/rnasel-hlai-proteogenomics-audit/)
- <samp>2026-12-23</samp> · [How −17 turns into NaN in a GPU router](https://birnayt.com/en/posts/fpcert-gpu-ir-verifier/)
- <samp>2026-12-23</samp> · [When the same tumor model isn't the same tumor: a 410,616-cell reproducibility audit](https://birnayt.com/en/posts/mc38-reproducibility-audit/)
- <samp>2026-12-23</samp> · [Four numerical bugs hiding in fast math and scientific code](https://birnayt.com/en/posts/numerical-edge-cases/)
- <samp>2026-12-23</samp> · [What a single-gene baseline reveals across 1.5M single cells](https://birnayt.com/en/posts/single-cell-immunotherapy-benchmark/)
<!-- WRITING:END -->

<samp><a href="https://birnayt.com/en/">All posts →</a> · <a href="https://birnayt.com/en/feed.xml">RSS</a></samp>

---

### Elsewhere & contact

- Professional: [LinkedIn](https://www.linkedin.com/in/lucasfrodriguesb/) · [apps@birnayt.com](mailto:apps@birnayt.com)
- Research: [ORCID](https://orcid.org/0009-0006-5816-4771) · [research@birnayt.com](mailto:research@birnayt.com)
- Support: [GitHub Sponsors](https://github.com/sponsors/birnayt) · [Buy Me a Coffee](https://buymeacoffee.com/birnayt)
