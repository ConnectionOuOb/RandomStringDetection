# RandomStringDetection research notes (2026)

Date: 2026-12-31. Branch: `dev` (created from `main`). Investigation only. Tokenizer/model not downloaded (Gemma 3 is gated; weights ~2 GB).

## Current state

Single module `RSD.py`: split a URL-like string on `.` and `-`, tokenize each part with `google/gemma-3-1b-it`, flag random if token/char ratio exceeds a length-dependent cutoff, with extra digit heuristics. Apache-2.0 LICENSE present. README in English and Traditional Chinese. Last push: 2025-09-12. No tests, no evaluation set, no pinned dependencies.

## Findings (unimplemented)

- Default model is gated ([google/gemma-3-1b-it](https://huggingface.co/google/gemma-3-1b-it)); first run needs HF login and accepts Gemma terms. `AutoTokenizer.from_pretrained` may still pull tokenizer files only, but access is not anonymous.
- `tokenize_parts` drops token id `0`. That matches Gemma pad, but also drops any real id 0 and keeps BOS/EOS if their ids are >0, which inflates ratios.
- README says all-digit rule applies to length `> 4`; code uses `strlen > 4` for the long-segment branch and `<= 4` as “short”. README also says consecutive short parts of length `< 4`. Docs and code disagree.
- `determine_url` returns False when there are fewer than 3 parts, so `evil.randomdga` is never scored.
- Word-like DGA domains can pass a tokenizer-ratio test. No TLD allow-list, no public-suffix handling.
- `padding=True` batches variable-length parts; correctness depends on the pad-id filter.

## Newer methods / libraries

- Fine-tuned LLMs for DGA/DNS exfil: [arXiv:2410.21723](https://arxiv.org/abs/2410.21723).
- Llama-3 SFT/ICL DGA detection: [arXiv:2411.03307](https://arxiv.org/abs/2411.03307).
- Zero/few-shot commercial LLMs on AGDs, false-positive risk: [JISA 2025](https://doi.org/10.1016/j.jisa.2025.104176).
- Character-level features still matter for random DGA strings ([CICN 2023](https://doi.org/10.1109/CICN59264.2023.10402303)).
- Keep a lexical baseline (entropy, digit ratio) beside tokenizer ratio.

## Candidate next experiments (CPU, tokenizer-only if license accepted)

1. Build a tiny labeled list: Tranco-like benign hosts vs public DGA samples. Measure precision/recall of current rules. Do not scrape live malware feeds in this pass.
2. Compare Gemma tokenizer vs a non-gated tokenizer (e.g. BERT/XLM-R) on the same list.
3. Count BOS/EOS/pad handling; freeze a unit test table. Do not download the 2 GB checkpoint if only the tokenizer is required.

## Risks

- Gated tokenizer blocks CI.
- High false positives on CDN/hex hostnames if deployed as a blocker.
- This is a detector heuristic, not a production DNS filter.

## What not to do yet

Do not fine-tune an LLM, do not download Gemma weights, do not change `main`, do not ship as a blocking control.
