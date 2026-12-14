# Beyond 16GB II: What Happens When You Push a Consumer GPU to One Million Tokens?

*My December experiments with a single RTX 5070 Ti: two precision formats, a million-token prompt, and the awkward difference between a fast benchmark and a useful AI system.*

![December research overview](figures/overview.svg)

I had a problem with my November results. They looked impressive, but one of the biggest numbers came with a catch.

The RTX 5070 Ti on my desk had generated text at a median 130.26 tokens per second after roughly 125,000 input tokens. I had also managed to retrieve a marker from an input approaching one million tokens. Nearly all of that second input, however, was already cached. I wanted to know what would happen if the model had to read a million new tokens.

And I wanted to know whether I was sacrificing too much model quality in pursuit of speed.

The December 6–10 experiments gave me a better answer than I expected. They also gave me several reasons not to trust a single headline number.

## First, two different kinds of speed

Imagine giving someone a huge document and asking them one question. They have to read it before they can write an answer. Reading and writing are separate jobs, and a person who writes quickly might still take a long time to read.

Language-model inference has a similar distinction. **Prefill** processes the input; **decode** produces the output. Time to first token (TTFT) tells you how long you wait before generation begins.

I used Windows, one RTX 5070 Ti with 16 GiB VRAM, 64 GiB system RAM, and Basalt 0.7.2 (recorded commit c696074aa1, driver 621.24). The main December 10 tests requested a 1,048,576-token context, INT8 KV cache, 65,536 resident KV tokens and one active request. These are local pack labels and runtime configurations, not official vendor benchmark runs.

## Four bits versus eight

The two Qwen4 packs in my tests were NVFP4 (34.38 GB) and MXFP8 (61.87 GB). Quantization is a way of storing numbers more compactly. Think of a spreadsheet whose cells use fewer bits, rather than assuming fewer bits means less intelligence. Both formats use block scaling; NVIDIA documents the different scaling granularity and value formats [1](https://docs.nvidia.com/cudnn/operations/BlockScaling/).

Neither pack fits wholly in my GPU memory. The engine reported expert placement of 8.3 GiB in VRAM and 8.6 GiB in RAM for NVFP4; MXFP8 placed 8.1 GiB in VRAM and 22.8 GiB in RAM. Those are expert-weight placements, not total memory allocations. The speed fixtures reported no experts stored on SSD.

| Workload | NVFP4 | MXFP8 |
|---|---:|---:|
| Conversation | 258.9 | 110.0 |
| Structured | 707.7 | 284.6 |
| Prose | 228.0 | 140.6 |

*Engine-reported decode tokens/s, default DFlash2 fixtures; one repetition per workload.*

![Decode comparison](figures/decode.svg)

The 707.7 number is tempting to put on a banner. But I would not tell someone that my chatbot runs at 708 tokens/s. The structured fixture generated 8,192 tokens, stopped at its length limit and accepted 97.5% of drafts. Conversation accepted 64.8%; prose 60.0%. The model outputs differed in length and stopping condition across formats. There was only one repetition.

The conversation result is more relevant to my everyday use, and even that needs repeat measurements. The structured result is interesting precisely because of how unusual the workload is.

## The million-token test

Both variants processed **1,016,081 input tokens with zero reused prefix tokens**. That is a genuinely new prefix, although it does not mean that the engine or operating-system caches started cold.

| Input tokens | NVFP4 prefill tok/s | MXFP8 prefill tok/s |
|---:|---:|---:|
| 16,676 | 13,234.9 | 9,561.9 |
| 133,205 | 16,951.5 | 11,749.6 |
| 532,733 | 13,239.5 | 9,930.3 |
| 1,016,081 | 10,522.9 | 8,273.2 |

![Time to first token](figures/prefill.svg)

At the largest prompt, I waited 96.69 seconds for NVFP4 to produce its first token and 122.96 seconds for MXFP8. Those times are far less dramatic than the throughput numbers. They are also what a user actually experiences.

In separate synthetic retrieval checks, both variants passed at 130,918, 523,422 and 998,274 input tokens. The largest checks took 95.52 and 123.02 seconds respectively, returning 153 and 154 completion tokens. A successful marker-retrieval test is evidence of a specific capability, not proof that the model can reason coherently over a million arbitrary tokens. Nor did these tests establish 259 tokens/s of sustained generation after a million-token prefill.

## Did I lose intelligence?

I re-read the original evaluation logs in UTF-8, matched the two configurations by benchmark and case ID, and deduplicated repeated IDs using the last recorded result. This yielded 160 unique matched cases. Thirteen were code syntax checks, so I excluded them from the descriptive correctness total.

| Task | MXFP8 | NVFP4 |
|---|---:|---:|
| AIME 2026 | 15/20 | 14/20 |
| GPQA Diamond physics | 17/18 | 18/18 |
| ARC-AGI-1 | 1/20 | 1/20 |
| ARC-AGI-2 public subset | 0/18 | 0/18 |
| BBH object tracking | 10/12 | 12/12 |
| BBH word sorting | 10/12 | 9/12 |
| BBH balanced brackets | 5/12 | 5/12 |
| BBH deduction | 12/12 | 12/12 |
| BBH arithmetic | 12/12 | 12/12 |
| BBH date understanding | 11/11 | 11/11 |
| **Descriptive total** | **93/147** | **94/147** |

![Paired outcomes](figures/quality.svg)

GPQA, BBH and ARC originate in quite different evaluation projects [6](https://arxiv.org/abs/2311.12022) [7](https://arxiv.org/abs/2210.09261) [8](https://arxiv.org/abs/1911.01547). Mixing the tasks in one count is a convenient description of this local subset, not a standardized intelligence score. Seven questions favored MXFP8, eight favored NVFP4; the other 132 had the same binary outcome. The two configurations struggled equally on the ARC subsets. The sample is too limited to establish equivalence or general superiority.

Separately, LiveCodeBench Hard generation returned 13/13 syntax-valid results for MXFP8 and 12/13 for NVFP4. That is **not** pass@1: the code was not executed against tests. The original benchmark is much more comprehensive [9](https://arxiv.org/abs/2403.07974).

The important part for me was the trade-off: I observed much higher short-fixture throughput, without an obvious accuracy collapse on these particular matched questions. That made NVFP4 worth using and investigating further.

## Why speculation helped — and why more wasn't always better

Speculative decoding lets a drafting mechanism propose candidate tokens before a target model verifies them. The foundational method describes how to preserve the target sampling distribution under its acceptance algorithm [2](https://arxiv.org/abs/2211.17192). Multi-token prediction [3](https://arxiv.org/abs/2404.19737) and block-diffusion drafting [4](https://arxiv.org/abs/2602.06036) offer related approaches to generating candidates. These papers explain the concepts; I have not independently verified that Basalt's implementation has every property of those papers.

| NVFP4 mode | Conversation | Structured | Prose |
|---|---:|---:|---:|
| Plain | 168.5 | 182.2 | 173.1 |
| MTP | 273.1 | 650.9 | 263.2 |
| DFlash2 (6 setting) | 282.8 | 660.7 | 228.7 |
| DFlash2 (12 setting) | 282.5 | 675.1 | 230.6 |

*Separate engine fixture sweep; decode tokens/s.*

MTP won the prose test among these configurations. DFlash2 with the 6 setting was slightly faster than 12 on conversation, but the difference is too small to interpret from a single run. Bigger draft windows did not automatically make generation faster. I have not completed a separate quality suite for every drafter setting.

## The experiment that took 24 minutes

Flash-Next was my reminder that a model can technically support a feature without being practical for my use.

Changing KV-cache formats, resident cache capacity and streaming helped some short chat tests. A DQ8 balanced MTP8 profile produced 13.6 tok/s; a separate IQ4XS NVFP4-KV tuning profile reached 48.8 tok/s. Cache compression is a research topic in its own right; KIVI, for example, explores a different low-bit cache quantization method [5](https://arxiv.org/abs/2402.02750). My profiles changed several variables at once and some overlapped with a download, so I cannot assign the improvement to any single setting.

An IQ4 Q4-stream MTP6 profile passed retrieval at 130,999, 523,811 and 998,999 tokens. The last request took 1,462.58 seconds — over 24 minutes — for 45 output tokens. Other configurations failed the longer checks. One unfinished evaluation was stopped, leaving 23 recorded Flash rows. I do not turn incomplete experiments into invented scores.

A separate December 6 round at 32K found Qwen4 Q4-XL at 9/80 versus Flash-Next IQ3_S at 11/80 on ARC-AGI-1. Both scored 105/120 across six BBH subsets, although their strengths differed. The ARC group took roughly 24 minutes for Qwen4 and 133 minutes for Flash-Next; the former also had eight truncated cases. This is a different experiment, not a matched comparison against December 10's 1M profiles.

## What I'd actually use

For this machine, NVFP4 is the more attractive everyday candidate from the measurements I have so far. It is faster on the short fixtures, processes new prefixes more quickly, and has a smaller recorded pack. The MXFP8 result is a valuable comparison, not a reason to declare eight-bit models obsolete.

My next experiment is less glamorous than another speed record: repeated identical fixtures, matched output limits, more hard reasoning questions, actual code execution, and sustained generation after a new million-token prompt.

I used to think the limiting number was 16 GB. It is more complicated than that. The real limitation is how the system spends memory, moves information and performs work. A million-token setting means very little unless you measure what happened when you actually used it.

## Data and reproducibility

- [December experiment data and technical notes](https://github.com/Superior-curtis/rtx5070ti-llm-research/blob/main/december-2026/README.md)
- [Hugging Face dataset landing page (mirror pending)](https://huggingface.co/datasets/Whatever0625/rtx5070ti-llm-benchmarks)
- [November research and reference benchmark](https://github.com/Superior-curtis/rtx5070ti-llm-research)
- [References and primary-record provenance](https://github.com/Superior-curtis/rtx5070ti-llm-research/blob/main/december-2026/REFERENCES.md)

All December figures are measured local results, not claims from the cited papers. The public data contain sanitized matched-case binary outcomes and aggregate measurements; no questions, model completions, internal paths, credentials or private system details are included. This is a single-machine exploratory study with incomplete evaluations and unreplicated speed fixtures. The source pack revisions and full prompts are not published, so full end-to-end reproduction is not established.

## References

1. [NVIDIA. Block Scaling (cuDNN documentation).](https://docs.nvidia.com/cudnn/operations/BlockScaling/)
2. [Leviathan, Kalman & Matias (2023). Fast Inference from Transformers via Speculative Decoding.](https://arxiv.org/abs/2211.17192)
3. [Gloeckle et al. (2024). Better & Faster Large Language Models via Multi-token Prediction.](https://arxiv.org/abs/2404.19737)
4. [Chen, Liang & Liu (2026). DFlash: Block Diffusion for Flash Speculative Decoding.](https://arxiv.org/abs/2602.06036)
5. [Liu et al. (2024). KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache.](https://arxiv.org/abs/2402.02750)
6. [Rein et al. (2023). GPQA: A Graduate-Level Google-Proof Q&A Benchmark.](https://arxiv.org/abs/2311.12022)
7. [Suzgun et al. (2022). Challenging BIG-Bench Tasks and Whether Chain-of-Thought Can Solve Them.](https://arxiv.org/abs/2210.09261)
8. [Chollet (2019). On the Measure of Intelligence.](https://arxiv.org/abs/1911.01547)
9. [Jain et al. (2024). LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code.](https://arxiv.org/abs/2403.07974)
