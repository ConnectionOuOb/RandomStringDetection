# RandomStringDetection 研究筆記（2026）

日期：2026-12-31。分支：`dev`（由 `main` 建立）。只做調查。未下載 tokenizer／模型（Gemma 3 需申請，權重約 2 GB）。

## 目前狀態

單一模組 `RSD.py`：把類 URL 字串依 `.` 與 `-` 切開，用 `google/gemma-3-1b-it` 對每段分詞，若 token／字元比超過依長度調整的門檻就標成隨機，並加上數字啟發式規則。已有 Apache-2.0 LICENSE。README 有英文與繁中。最後推送：2025-09-12。沒有測試、沒有評估集、沒有鎖定相依版本。

## 發現（尚未修正）

- 預設模型需申請（[google/gemma-3-1b-it](https://huggingface.co/google/gemma-3-1b-it)）；第一次執行要登入 HF 並接受 Gemma 條款。`AutoTokenizer.from_pretrained` 可能只拉 tokenizer，但仍不是匿名存取。
- `tokenize_parts` 丟掉 token id `0`。這符合 Gemma pad，但也會丟掉真正的 id 0，且若 BOS／EOS 的 id >0 會被算進去，比率被抬高。
- README 寫全數字規則適用長度 `> 4`；程式長段分支是 `strlen > 4`，`<= 4` 當短段。README 又寫連續短段長度 `< 4`。文件與程式不一致。
- 段數少於 3 時 `determine_url` 直接回 False，因此 `evil.randomdga` 不會被評分。
- 像單字的 DGA 網域可能通過 tokenizer 比率測試。沒有 TLD 允許清單，也沒有 public suffix 處理。
- `padding=True` 會把不等長片段組成 batch；正確性依賴 pad-id 過濾。

## 較新方法／函式庫

- 微調 LLM 做 DGA／DNS 外洩偵測：[arXiv:2410.21723](https://arxiv.org/abs/2410.21723)。
- Llama-3 SFT／ICL 偵測 DGA：[arXiv:2411.03307](https://arxiv.org/abs/2411.03307)。
- 商用 LLM 零樣本／少樣本偵測 AGD，以及誤報風險：[JISA 2025](https://doi.org/10.1016/j.jisa.2025.104176)。
- 隨機 DGA 字串仍重視字元級特徵（[CICN 2023](https://doi.org/10.1109/CICN59264.2023.10402303)）。
- tokenizer 比率之外，保留詞彙基線（熵、數字比例）。

## 候選下一步實驗（CPU；若接受授權則只載 tokenizer）

1. 建很小的標註清單：類 Tranco 的正常主機 vs 公開 DGA 樣本。量目前規則的 precision／recall。本輪不要爬即時惡意程式情資。
2. 在同一清單上比較 Gemma tokenizer 與非 gated tokenizer（例如 BERT／XLM-R）。
3. 清點 BOS／EOS／pad 處理，凍結一張單元測試表。若只需要 tokenizer，不要下載 2 GB 權重。

## 風險

- gated tokenizer 會擋住 CI。
- 若當成封鎖器，CDN／十六進位主機名容易誤報。
- 這是偵測啟發式，不是正式 DNS 過濾器。

## 暫時不要做

不要微調 LLM、不要下載 Gemma 權重、不要改 `main`、不要當成封鎖控制上線。
