# Random String Detection

A system for detecting random strings, such as those found in DGA (Domain Generation Algorithm) domains, by leveraging the tokenization behavior of Large Language Models (LLMs).

繁體中文： [README.zh-TW.md](README.zh-TW.md)

Research notes and the 2026 line-by-line audit (investigation only; tokenizer/model not downloaded; production code unchanged):

- English: [docs/research-2026.md](docs/research-2026.md)
- 繁體中文: [docs/research-2026.zh-TW.md](docs/research-2026.zh-TW.md)

Daily research work lives on `dev`. Do not treat `main` as the research branch.

## Core Principle

The fundamental concept behind this detection mechanism is how LLM tokenizers process strings.

- **Meaningful Words:** Words that are part of a language (e.g., "HelloWorld", "program") are typically represented by a small number of long tokens from the model's vocabulary.
- **Random Strings:** Nonsensical strings of characters (e.g., "sdajshdkahsdkajshd") are broken down by the tokenizer into many short, often single-character, tokens.

By calculating the ratio of the number of tokens to the string's length (`token_count / string_length`), we can effectively quantify its randomness. A higher ratio suggests a higher probability that the string is random.

## How It Works

The algorithm follows a multi-step process to analyze a given URL or string:

1. **String Segmentation**: The input string is first split into smaller parts based on common delimiters such as `.` and `-`. For example, `372-aad-485.mktoutil.com` becomes `["372", "aad", "485", "mktoutil", "com"]`.

2. **Tokenization**: Each segment is individually tokenized using a pre-trained LLM tokenizer (default in code: `google/gemma-3-1b-it`). That model is gated on Hugging Face.

3. **Dynamic Cutoff Calculation**: A static threshold for the token ratio is insufficient, as shorter strings naturally have a higher token-to-character ratio. The code uses:

   `cutoff = num_const + 1.5 / string_length`

   where `num_const` is a base constant (`0.50` strict, `0.37` lenient). See `RSD.py:27-44`.

4. **Heuristic Analysis**: A string is flagged as random if any segment meets a rule in `RSD.py:77-136`. The implementation details, including length cut-overs that do not match every sentence in older README text, are listed in the research notes.

`determine_url` returns `False` when the split produces fewer than 3 parts (`RSD.py:146-147`). Two-label names such as `evil.randomdga` are never scored.

## Usage

```python
from RSD import RandomStringUrlDetection

rsd_tool = RandomStringUrlDetection()

target_strings = [
    "abc123.456.com",
    "sdajshdkahsdkajshdakjsd.123.com",  # Random
    "LoveAndPeace.nctu.com",
    "12304-56454.nycu.com",  # Random
    "HelloWorld.program.com",
    "sd13-2sd2a13sd.com",  # Random
]

for target_string in target_strings:
    is_random = rsd_tool.determine_url(target_string)
    print(f"'{target_string}': {'Random' if is_random else 'Legitimate'}")
```

The first construction downloads the tokenizer (and may require a Hugging Face login for the gated Gemma model). This research pass does not download Gemma weights.

## Dependencies

- `transformers`
- PyTorch (pulled in by the tokenizer path that requests `return_tensors="pt"`)

There is no `requirements.txt` and no pinned versions.

## License

This repository includes an Apache License 2.0 `LICENSE` file. The Gemma tokenizer/model is under Google’s Gemma terms, which are separate from this repository’s Apache-2.0 license.
