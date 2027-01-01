# 隨機字串偵測

本系統利用大型語言模型（LLM）的分詞行為，來偵測如 DGA（Domain Generation Algorithm）網域中的隨機字串。

English: [README.md](README.md)

研究筆記與 2026 逐行稽核（只做調查；未下載 tokenizer／模型；不改正式程式）：

- English: [docs/research-2026.md](docs/research-2026.md)
- 繁體中文: [docs/research-2026.zh-TW.md](docs/research-2026.zh-TW.md)

日常研究在 `dev`。請勿把 `main` 當成研究分支。

## 核心原理

此偵測機制的基礎概念，源於 LLM 分詞器處理字串的方式：

- **有意義的詞彙**：屬於某個語言的詞彙（例如 `"HelloWorld"`、`"program"`），通常會被模型詞彙庫中少量且較長的 token 來表示。
- **隨機字串**：無意義的字元序列（例如 `"sdajshdkahsdkajshd"`），會被分詞器拆成許多短的、甚至單一字元的 token。

透過計算「token 數量」與「字串長度」的比率（`token_count / string_length`），可以量化其隨機性。比率越高，代表該字串是隨機產生的可能性越大。

## 運作方式

此演算法透過多個步驟來分析給定的 URL 或字串：

1. **字串切分**：輸入字串先依常見分隔符（如 `.` 與 `-`）拆成較小片段。例如 `372-aad-485.mktoutil.com` 會變成 `["372", "aad", "485", "mktoutil", "com"]`。

2. **分詞（Tokenization）**：每個片段使用預訓練 LLM 分詞器（程式預設 `google/gemma-3-1b-it`）。該模型在 Hugging Face 需要申請。

3. **動態門檻值計算**：固定門檻不夠，因為較短字串天生就有較高的 token／字元比。程式使用：

   `cutoff = num_const + 1.5 / string_length`

   其中 `num_const` 是基礎常數（嚴格 `0.50`，寬鬆 `0.37`）。見 `RSD.py:27-44`。

4. **經驗法則分析**：只要某個片段符合 `RSD.py:77-136` 的任一規則，整個字串就會被標成隨機。實作細節（含長度切點與舊 README 句子不完全一致之處）列在研究筆記。

切分後段數少於 3 時，`determine_url` 直接回 `False`（`RSD.py:146-147`）。像 `evil.randomdga` 這種兩段名稱不會被評分。

## 使用方法

```python
from RSD import RandomStringUrlDetection

rsd_tool = RandomStringUrlDetection()

target_strings = [
    "abc123.456.com",
    "sdajshdkahsdkajshdakjsd.123.com",  # 隨機
    "LoveAndPeace.nctu.com",
    "12304-56454.nycu.com",  # 隨機
    "HelloWorld.program.com",
    "sd13-2sd2a13sd.com",  # 隨機
]

for target_string in target_strings:
    is_random = rsd_tool.determine_url(target_string)
    print(f"'{target_string}': {'隨機' if is_random else '合法'}")
```

第一次建立物件會下載 tokenizer（gated Gemma 模型可能需要 Hugging Face 登入）。本輪研究不下載 Gemma 權重。

## 相依套件

- `transformers`
- PyTorch（分詞路徑要求 `return_tensors="pt"`，會一併需要）

沒有 `requirements.txt`，也沒有鎖定版本。

## 授權

本倉庫附有 Apache License 2.0 的 `LICENSE` 檔。Gemma tokenizer／模型適用 Google 的 Gemma 條款，與本倉庫的 Apache-2.0 是分開的。
