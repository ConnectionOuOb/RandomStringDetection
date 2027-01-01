# RandomStringDetection research notes (2026)

Date: 2027-01-01. Branch: `dev` (from `main`). Investigation and documentation only. Tokenizer/model not downloaded (Gemma 3 is gated; weights ~2 GB). Production code unchanged.

Bilingual pair: [research-2026.zh-TW.md](research-2026.zh-TW.md). Project overview: [README.md](../README.md), [README.zh-TW.md](../README.zh-TW.md).

## Current state

Single module `RSD.py`: split a URL-like string on `.` and `-`, tokenize each part with `google/gemma-3-1b-it`, flag random if token/char ratio exceeds a length-dependent cutoff, with extra digit heuristics. Apache-2.0 `LICENSE` present. README in English and Traditional Chinese. No tests, no evaluation set, no pinned dependencies, no `requirements.txt`. `.gitignore` is a large generic Python template and ignores `docs/_build/` (`RandomStringDetection/.gitignore:72`) but not `docs/research-2026*.md`.

## Line-by-line findings (unimplemented)

### Tokenizer and access

- `RSD.py:20-24` — Default model `google/gemma-3-1b-it` is gated ([model card](https://huggingface.co/google/gemma-3-1b-it)). First run needs HF login and Gemma terms. `AutoTokenizer.from_pretrained` may pull tokenizer files only, but access is not anonymous.
- `RSD.py:25` — `__init__` ends with `return None` (harmless, unusual).
- `RSD.py:16-18` — Class attributes `rate_most`, `seperators` (typo for separators), and `tokenizer` are declared on the class. `rate_most` is never read.
- `RSD.py:58` — `self.tokenizer(parts, return_tensors="pt", padding=True)` batches variable-length parts and requires PyTorch.
- `RSD.py:60-63` — Drops token id `0`. That matches Gemma pad id, but also drops any real id 0 and keeps BOS/EOS if their ids are `> 0`, which inflates ratios.
- `RSD.py:54-64` — Annotated return type is `list[int]`; the function returns a list of token-id lists.

### Split and scoring

- `RSD.py:50-52` — Replaces `.` and `-` with spaces, then `split(" ")`. Consecutive separators produce empty parts. Empty parts are later skipped in `is_random` (`RSD.py:98-99`) but still occupy a slot in `tensors` / `lens`.
- `RSD.py:66-75` — `str_stats` returns `[length, digit_ratio]`. Empty string returns `[0.0, 0.0]`.
- `RSD.py:27-44` — `dynamic_cutoff` divides by `str_len` with no zero guard. Callers skip `strlen == 0` before calling it (`RSD.py:98-99`, `RSD.py:103-104`).
- `RSD.py:111-118` — Long-segment branch is `strlen > 4`. Length 4 is treated as short.
- `RSD.py:119-126` — Short branch (`strlen <= 4`) flags two consecutive all-digit shorts, or two consecutive shorts over the lenient cutoff. Inline comments say “less than 4” (`RSD.py:87-88`, `RSD.py:120`, `RSD.py:124`), which does not match `<= 4`.
- `RSD.py:106-107` — `all_alpha = rate_digit == 0.0` is true for punctuation-only segments (no digits), so the digit-alpha-digit special case can fire on non-letters.
- `RSD.py:129-131` — Special case `digit-only -> alpha-only -> digit-only` does not check segment length. Comment example is `372-aad-485` (`RSD.py:128`).
- `RSD.py:133-134` — `prev_all_digit` / `prev_over_lenient` update on every non-empty part, including long parts. A long part can arm the next short-part pair.
- `RSD.py:146-147` — `if len(parts) < 3: return False`. `evil.randomdga` is never scored. A trailing dot can also change the part count.
- `RSD.py:150-152` — Empty tensor list returns `False`.
- `RSD.py:154-157` — `is_random` zips `tensors` with `str_stats` for every part, including empties that `tokenize_parts` still tokenized.

### Docs vs code, packaging, license

- Older README wording said the all-digit rule applies to length `> 4` and also mentioned consecutive short parts of length `< 4`. Code uses `> 4` vs `<= 4`. The `dev` READMEs now point at the research notes for the exact cut-over.
- `RSD.py:160-174` — `main()` sample list is not identical to the README usage list (`RandomString.Generator.top` is extra in `main`).
- No unit tests. No TLD / public-suffix handling. Word-like DGA domains can pass a tokenizer-ratio test.
- Apache-2.0 covers this repository. Gemma weights/tokenizer remain under Gemma terms.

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
- Two-label domains are never scored.
- This is a detector heuristic, not a production DNS filter.

## What not to do yet

Do not fine-tune an LLM, do not download Gemma weights, do not change `main`, do not ship as a blocking control, do not patch `RSD.py` on this research pass.
