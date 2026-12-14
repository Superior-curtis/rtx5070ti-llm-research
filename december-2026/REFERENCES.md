# References

1. [NVIDIA. Block Scaling (cuDNN documentation).](https://docs.nvidia.com/cudnn/operations/BlockScaling/) — NVFP4 and MXFP8 format definitions; does not verify this engine's implementation.
2. [Leviathan, Kalman & Matias (2023). Fast Inference from Transformers via Speculative Decoding.](https://arxiv.org/abs/2211.17192) — Principle of draft verification; the paper's speedups are not this study's results.
3. [Gloeckle et al. (2024). Better & Faster Large Language Models via Multi-token Prediction.](https://arxiv.org/abs/2404.19737) — MTP background; not evidence of the local implementation.
4. [Chen, Liang & Liu (2026). DFlash: Block Diffusion for Flash Speculative Decoding.](https://arxiv.org/abs/2602.06036) — Parallel drafting background; not verification of Basalt's DFlash2 implementation.
5. [Liu et al. (2024). KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache.](https://arxiv.org/abs/2402.02750) — KV-cache quantization context; this study does not claim to implement KIVI.
6. [Rein et al. (2023). GPQA: A Graduate-Level Google-Proof Q&A Benchmark.](https://arxiv.org/abs/2311.12022) — Benchmark origin.
7. [Suzgun et al. (2022). Challenging BIG-Bench Tasks and Whether Chain-of-Thought Can Solve Them.](https://arxiv.org/abs/2210.09261) — BBH benchmark origin.
8. [Chollet (2019). On the Measure of Intelligence.](https://arxiv.org/abs/1911.01547) — ARC benchmark motivation; not an official ARC score.
9. [Jain et al. (2024). LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code.](https://arxiv.org/abs/2403.07974) — Code evaluation context; local syntax checks are not official pass@1.

## Primary experimental records

Local files dated 2026-12-06–10: paired-20261210/REPORT.md; qwen4-high-precision-20261210/REPORT.md and both eval.jsonl files; paired default-speed JSONs; flash-1m-accelerated-20261210/REPORT.md; flash-1m-tuning-20261210/REPORT.md; Qwen4Lab/round-20261206 summary JSONs. Public extracts are in this release; original prompts, outputs, paths, credentials and machine identifiers are excluded.
