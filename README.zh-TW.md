# 隨機字串偵測

本系統利用大型語言模型（LLM）的分詞行為，來偵測如 DGA（Domain Generation Algorithm）域名中的隨機字串。

## 核心原理

此偵測機制的基礎概念，源於 LLM 分詞器處理字串的方式：
- **有意義的詞彙**: 屬於某個語言的詞彙（例如 "HelloWorld"、"program"），通常會被模型詞彙庫中少量且較長的 token 來表示。
- **隨機字串**: 無意義的字元序列（例如 "sdajshdkahsdkajshd"），會被分詞器拆解成許多短的、甚至單一字元的 token。

透過計算「Token 數量」與「字串長度」的比率（`token_count / string_length`），我們可以有效地量化其隨機性。比率越高，代表該字串是隨機產生的可能性越大。

## 運作方式

此演算法透過多個步驟來分析給定的 URL 或字串：

1.  **字串切分**: 輸入的字串首先會根據常見的分隔符（如 `.` 和 `-`）被拆分成數個較小的部分。例如，`372-aad-485.mktoutil.com` 會變成 `["372", "aad", "485", "mktoutil", "com"]`。

2.  **分詞 (Tokenization)**: 每個部分都會使用一個預訓練的 LLM 分詞器（例如 Gemma 模型家族）進行獨立分詞。

3.  **動態門檻值計算**: 對於 Token 比率，使用一個固定的門檻值是不夠的，因為較短的字串天生就容易有較高的 token-to-character 比率。為了解決這個問題，系統會根據每個部分的長度，為其計算一個動態的門檻值。公式如下：

    $$\text{cutoff} = \text{num\_const} + \frac{1.5}{\text{string\_length}}$$
    其中 `num_const` 是一個基礎常數，可以根據需求調整其嚴格度（例如，嚴格模式為 `0.50`，寬鬆模式為 `0.37`）。這確保了較短的字串會採用一個更寬鬆（即更高）的門檻值。

4.  **經驗法則分析 (Heuristic Analysis)**: 系統會應用一系列規則來判斷字串是否為隨機。只要其任何一部分符合以下任一條件，整個字串就會被標記為隨機：
    - 該部分完全由數字組成（適用於長度大於 4 的字串部分）。
    - 該部分的 Token 比率超過了為其計算出的動態門檻值。
    - 連續兩個短字串部分都完全由數字組成。
    - 連續兩個短字串部分的 Token 比率都超過了寬鬆模式的門檻值。
    - 偵測到 `純數字` -> `純字母` -> `純數字` 的特殊組合模式（例如 `372-aad-485`）。

## 使用方法

這是一個如何使用 `RandomStringUrlDetection` 類別的基本範例：

```python
from RSD import RandomStringUrlDetection

# 初始化偵測器
rsd_tool = RandomStringUrlDetection()

# 待測試的字串列表
target_strings = [
    "abc123.456.com",
    "sdajshdkahsdkajshdakjsd.123.com", # 隨機
    "LoveAndPeace.nctu.com",
    "12304-56454.nycu.com", # 隨機
    "HelloWorld.program.com",
    "sd13-2sd2a13sd.com", # 隨機
]

for target_string in target_strings:
    is_random = rsd_tool.determine_url(target_string)
    print(f"'{target_string}': {'隨機' if is_random else '合法'}")

```

## 相依套件
- `transformers`
