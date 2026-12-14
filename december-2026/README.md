# December 2026 benchmark release

[Read the article](ARTICLE.md) · [References](REFERENCES.md) · [Hugging Face benchmark dataset](https://huggingface.co/datasets/Whatever0625/rtx5070ti-llm-benchmarks)

![Overview](figures/overview.svg)

This release contains 160 matched binary outcomes, including 13 syntax-only coding checks; 10 short-generation fixture rows, 8 new-prefix prefill rows, and 9 successful synthetic retrieval rows. The primary logs were reviewed on the original desktop. Rows are derived extracts rather than full raw logs.

| File | Meaning |
|---|---|
| paired-cases.csv | One row per matched case, anonymous sequential pair ID; last record per section + original ID |
| paired-summary.csv | Per-task totals and discordant outcomes |
| decode.csv | Engine-reported decode rate per workload; optional output length and draft acceptance fields blank if not extracted |
| prefill.csv | Input tokens, reused tokens, engine prefill rate and TTFT |
| retrieval.csv | Successful synthetic retrieval results, actual prompt and completion lengths, request wall time; selected successful rows only |

Hardware: RTX 5070 Ti 16 GiB, 64 GiB RAM, Windows. Basalt 0.7.2 commit c696074aa1, driver 621.24, 1,048,576 configured context, INT8 KV and 65,536 resident KV for main tests, one model/request. Default speed runs used DFlash2. Speed fixtures have one repetition. No full prompt/weight revisions or complete environment lockfile are supplied. Comparisons of Flash and Qwen4 across other settings are contextual, not controlled A/B. No official leaderboard metrics are claimed. No code execution, HLE, MMMU or BFCL results inferred. See [ARTICLE.md](ARTICLE.md) and [REFERENCES.md](REFERENCES.md).

## Verify locally

`python verify.py` (Python 3.9+, standard library). Recomputes paired counts from the public CSVs; not an inference reproduction script.
