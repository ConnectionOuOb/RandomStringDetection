# RandomStringDetection 研究筆記（2026）

日期：2027-01-01。分支：`dev`（由 `main` 建立）。只做調查與文件。未下載 tokenizer／模型（Gemma 3 需申請，權重約 2 GB）。不改正式程式。

雙語對照：[research-2026.md](research-2026.md)。專案說明：[README.md](../README.md)、[README.zh-TW.md](../README.zh-TW.md)。

## 目前狀態

單一模組 `RSD.py`：把類 URL 字串依 `.` 與 `-` 切開，用 `google/gemma-3-1b-it` 對每段分詞，若 token／字元比超過依長度調整的門檻就標成隨機，並加上數字啟發式規則。已有 Apache-2.0 `LICENSE`。README 有英文與繁中。沒有測試、沒有評估集、沒有鎖定相依版本、沒有 `requirements.txt`。`.gitignore` 是很大的通用 Python 樣板，會忽略 `docs/_build/`（`RandomStringDetection/.gitignore:72`），但不會忽略 `docs/research-2026*.md`。

## 逐行發現（尚未修正）

### Tokenizer 與存取

- `RSD.py:20-24` — 預設模型 `google/gemma-3-1b-it` 需申請（[模型卡](https://huggingface.co/google/gemma-3-1b-it)）。第一次執行要登入 HF 並接受 Gemma 條款。`AutoTokenizer.from_pretrained` 可能只拉 tokenizer，但仍不是匿名存取。
- `RSD.py:25` — `__init__` 以 `return None` 結束（無害，但不尋常）。
- `RSD.py:16-18` — 類別屬性 `rate_most`、`seperators`（separators 的錯字）、`tokenizer` 宣告在類別上。`rate_most` 從未被讀取。
- `RSD.py:58` — `self.tokenizer(parts, return_tensors="pt", padding=True)` 會把不等長片段組成 batch，並且需要 PyTorch。
- `RSD.py:60-63` — 丟掉 token id `0`。這符合 Gemma pad，但也會丟掉真正的 id 0，且若 BOS／EOS 的 id `> 0` 會被算進去，比率被抬高。
- `RSD.py:54-64` — 註記回傳型別是 `list[int]`；實際回傳的是 token id 清單的清單。

### 切分與評分

- `RSD.py:50-52` — 把 `.` 與 `-` 換成空白再 `split(" ")`。連續分隔符會產生空片段。空片段之後在 `is_random` 被跳過（`RSD.py:98-99`），但仍佔 `tensors`／`lens` 的一格。
- `RSD.py:66-75` — `str_stats` 回傳 `[長度, 數字比例]`。空字串回 `[0.0, 0.0]`。
- `RSD.py:27-44` — `dynamic_cutoff` 除以 `str_len`，沒有防零。呼叫端在呼叫前會跳過 `strlen == 0`（`RSD.py:98-99`、`RSD.py:103-104`）。
- `RSD.py:111-118` — 長段分支是 `strlen > 4`。長度 4 被當成短段。
- `RSD.py:119-126` — 短段分支（`strlen <= 4`）會在連續兩個全數字短段、或連續兩個超過寬鬆門檻的短段時標成隨機。行內註解寫「小於 4」（`RSD.py:87-88`、`RSD.py:120`、`RSD.py:124`），與 `<= 4` 不一致。
- `RSD.py:106-107` — `all_alpha = rate_digit == 0.0` 對只有標點、沒有數字的片段也為真，因此「數字-字母-數字」特例可能在非字母片段上觸發。
- `RSD.py:129-131` — 特例 `純數字 -> 純字母 -> 純數字` 不檢查片段長度。註解例子是 `372-aad-485`（`RSD.py:128`）。
- `RSD.py:133-134` — `prev_all_digit`／`prev_over_lenient` 在每個非空片段都會更新，包括長段。長段可以為下一個短段配對上膛。
- `RSD.py:146-147` — `if len(parts) < 3: return False`。`evil.randomdga` 不會被評分。結尾的點也會改變段數。
- `RSD.py:150-152` — tensor 清單為空時回 `False`。
- `RSD.py:154-157` — `is_random` 把 `tensors` 與每個片段的 `str_stats` 對齊，包含 `tokenize_parts` 仍分詞過的空片段。

### 文件與程式、打包、授權

- 舊 README 寫全數字規則適用長度 `> 4`，又寫連續短段長度 `< 4`。程式使用 `> 4` 對 `<= 4`。`dev` 的 README 現已把確切切點指向研究筆記。
- `RSD.py:160-174` — `main()` 範例清單與 README 使用清單不完全相同（`main` 多了 `RandomString.Generator.top`）。
- 沒有單元測試。沒有 TLD／public suffix 處理。像單字的 DGA 網域可能通過 tokenizer 比率測試。
- Apache-2.0 涵蓋本倉庫。Gemma 權重／tokenizer 仍適用 Gemma 條款。

## 較新方法／函式庫

- 微調 LLM 做 DGA／DNS 外洩偵測：[arXiv:2410.21723](https://arxiv.org/abs/2410.21723)。
- Llama-3 SFT／ICL 偵測 DGA：[arXiv:2411.03307](https://arxiv.org/abs/2411.03307)。
- 商用 LLM 零樣本／少樣本偵測 AGD，以及誤報風險：[JISA 2025](https://doi.org/10.1016/j.jisa.2025.104176)。
- 隨機 DGA 字串仍重視字元級特徵（[CICN 2023](https://doi.org/10.1109/CICN59264.2023.10402303)）。
- tokenizer 比率之外，保留詞彙基線（熵、數字比例）。

## 候選下一步實驗（CPU；若接受授權則只載 tokenizer）

1. 建很小的標註清單：類 Tranco 的正常主機對公開 DGA 樣本。量目前規則的 precision／recall。本輪不要爬即時惡意程式情資。
2. 在同一清單上比較 Gemma tokenizer 與非 gated tokenizer（例如 BERT／XLM-R）。
3. 清點 BOS／EOS／pad 處理，凍結一張單元測試表。若只需要 tokenizer，不要下載 2 GB 權重。

## 風險

- gated tokenizer 會擋住 CI。
- 若當成封鎖器，CDN／十六進位主機名容易誤報。
- 兩段式網域永遠不會被評分。
- 這是偵測啟發式，不是正式 DNS 過濾器。

## 暫時不要做

不要微調 LLM、不要下載 Gemma 權重、不要改 `main`、不要當成封鎖控制上線、本輪研究不要改 `RSD.py`。
