# Random String Detection

A system for detecting random strings, such as those found in DGA (Domain Generation Algorithm) domains, by leveraging the tokenization behavior of Large Language Models (LLMs).

## Core Principle

The fundamental concept behind this detection mechanism is how LLM tokenizers process strings.
- **Meaningful Words:** Words that are part of a language (e.g., "HelloWorld", "program") are typically represented by a small number of long tokens from the model's vocabulary.
- **Random Strings:** Nonsensical strings of characters (e.g., "sdajshdkahsdkajshd") are broken down by the tokenizer into many short, often single-character, tokens.

By calculating the ratio of the number of tokens to the string's length (`token_count / string_length`), we can effectively quantify its randomness. A higher ratio suggests a higher probability that the string is random.

## How It Works

The algorithm follows a multi-step process to analyze a given URL or string:

1.  **String Segmentation**: The input string is first split into smaller parts based on common delimiters such as `.` and `-`. For example, `372-aad-485.mktoutil.com` becomes `["372", "aad", "485", "mktoutil", "com"]`.

2.  **Tokenization**: Each segment is individually tokenized using a pre-trained LLM tokenizer (e.g., from the Gemma family).

3.  **Dynamic Cutoff Calculation**: A static threshold for the token ratio is insufficient, as shorter strings naturally have a higher token-to-character ratio. To address this, a dynamic cutoff value is calculated for each segment based on its length. The formula is:

    $$\text{cutoff} = \text{num\_const} + \frac{1.5}{\text{string\_length}}$$
    Where `num_const` is a base constant that can be adjusted for strictness (e.g., `0.50` for strict mode, `0.37` for lenient mode). This ensures that shorter segments are held to a more lenient (higher) cutoff value.

4.  **Heuristic Analysis**: The system applies a set of rules to determine if the string is random. A string is flagged as random if any of its segments meet one of the following criteria:
    - The segment consists entirely of digits (for segments longer than 4 characters).
    - The segment's token ratio exceeds the calculated dynamic cutoff value.
    - Two consecutive short segments are both entirely numeric.
    - Two consecutive short segments both have a token ratio exceeding the lenient cutoff.
    - A special pattern of `digit-only` -> `alpha-only` -> `digit-only` segments is detected (e.g., `372-aad-485`).

## Usage

Here is a basic example of how to use the `RandomStringUrlDetection` class:

```python
from RSD import RandomStringUrlDetection

# Initialize the detector
rsd_tool = RandomStringUrlDetection()

# A list of strings to test
target_strings = [
    "abc123.456.com",
    "sdajshdkahsdkajshdakjsd.123.com", # Random
    "LoveAndPeace.nctu.com",
    "12304-56454.nycu.com", # Random
    "HelloWorld.program.com",
    "sd13-2sd2a13sd.com", # Random
]

for target_string in target_strings:
    is_random = rsd_tool.determine_url(target_string)
    print(f"'{target_string}': {'Random' if is_random else 'Legitimate'}")

```

## Dependencies
- `transformers`
