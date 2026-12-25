# 資料

全部在 `data/`。數量以 2026-12-25 為準。

| 檔案 | 內容 | 怎麼更新 |
|---|---|---|
| `guide.json` | 33 個開箱步驟、7 組日常操作共 28 步、12 則排解、48 個來源 | 手改 |
| `materials.json` | 47 種材料的進料與噴嘴相容性 | 對照官方表格手改 |
| `colors.json` | 342 種官方顏色 | `tools\update_colors.py`，會整個覆寫 |
| `colors_shop.json` | 9 種只在中國官方商城看到的新色 | 手改 |
| `color_aliases.json` | 30 色的常用名與別名 | 手改 |
| `sites.json` | 64 個網站、91 個連結 | 手改 |

改完執行 `tools\check_content.py`。加上 `--online` 會連線檢查圖片與網址。

## guide.json

| 欄位 | 說明 |
|---|---|
| `checked` | 查核日期 |
| `imgBase` | 圖片網址前綴，代號是單一字母 |
| `sources` | `{代號: {t 標題, u 網址, k 類別, by 出處, lang 語言, n 說明}}` |
| `setup` | 開箱章節：`id`、`title`、`color`、`videos`、`steps` |
| `ops` | 日常操作：同上，另有 `sum` 摘要和 `group` 分組 |
| `trouble` | 排解：`q` 狀況、`lvl`、`tag`、`why`、`do`、`src` |

來源類別 `k`：`manual`、`video`、`forum`、`review`、`shop`、`software`。

步驟欄位：

| 欄位 | 必填 | 說明 |
|---|---|---|
| `id` | 是 | 全檔唯一。進度靠它記錄，不要隨便改 |
| `title`、`goal` | 是 | 標題與這一步的目的 |
| `do` | 是 | 動作清單 |
| `src` | 是 | 來源代號清單 |
| `img` | 否 | `[["U/001.png", "說明"]]`，斜線前是 `imgBase` 代號 |
| `notes` | 否 | `[[等級, 文字]]`，等級是 `stop`、`care`、`tip` |
| `check` | 否 | 全部勾選後才能按下一步 |
| `tool` | 否 | 只有 `fit`，顯示空間檢查 |

排解的 `lvl`：`stop` 先停機、`care` 可自行處理、`ok` 正常或小問題。

## materials.json

`hot` 有 10 格，依序是一般熱端 0.2、0.4、0.6、0.8，高流量 0.4、0.6、0.8，以及 2.85 mm 熱端 0.4、0.6、0.8。`feed` 有 3 格，依序是 AMS 上下料嘴、AMS 直通口、機背外掛。

數值 0 是不可用，1 是不推薦，2 是可用。`null` 代表官方表格沒有列出。

## colors.json

```json
{"id": "10300", "type": "PLA Basic", "zh": "橙色", "en": "Orange", "code": "A0", "kind": "solid", "hex": ["#FF6A13FF"]}
```

- `id` 是 5 位數色號，也是和其他檔案對應的鍵。
- `kind`：`solid` 單色、`gradient` 漸變、`multi` 多拼色。
- `hex` 是 RRGGBBAA，最後兩碼是不透明度。

來源是 Bambu Studio GitHub 的 [filaments_color_codes.json](https://github.com/bambulab/BambuStudio/blob/master/resources/profiles/BBL/filament/filaments_color_codes.json)，檔案日期 2026-11-03。更新工具用 zhconv 把簡體轉成台灣繁體，並把「巖」改回「岩」。

## colors_shop.json

格式和 `colors.json` 的項目相同，加上 `"shop": true`，英文名與字母代碼留空。

這 9 色來自中國官方商城的 [PLA Pure 頁](https://store.bambulab.cn/products/pla-pure)，色碼取自商城色塊圖的中心。同樣的方法用在 34 個已知顏色上，每個色版的誤差是 0 或 1。官方檔收錄後，內容檢查會提醒刪掉這裡的項目。

## color_aliases.json

```json
{"id": "10602", "zh": "灰藍", "alias": ["藍灰"], "src": ["s_3b", "s_jb", "s_pr"]}
```

- `zh` 是主要顯示名，`alias` 放括號裡，`src` 是依據的來源代號。
- 官方名稱一定要出現在 `zh` 或 `alias` 裡，檢查工具會擋。
- 別名必須有通路頁面為證。有標色號的頁面用色號對應；造峯與燦坤沒有標色號，是依顏色對應的。
- 論壇和 PTT 上沒有找到能對應色號的俗稱討論，所以沒有收。

## sites.json

`groups` 裡每組有 `t` 標題、`n` 說明、`items`。每個項目有 `t`、`n` 和 `links`，格式是 `[["官網", "https://…"]]`。網址必須是 https，而且不能重複。
