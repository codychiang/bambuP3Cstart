# 架構

```
P3CGuide.exe（或 start.bat → app.py）
 ├─ ThreadingHTTPServer，只聽 127.0.0.1，隨機連接埠
 │   ├─ 靜態檔 web/
 │   └─ /api/content、/api/state、/api/open
 └─ pywebview 視窗（WebView2）載入上面的網址
```

伺服器只用標準函式庫。前端是單頁程式，沒有框架，也不需要建置。

## 檔案

| 路徑 | 職責 |
|---|---|
| `app.py` | 伺服器、存檔、合併資料、開視窗 |
| `web/app.js` | 所有畫面與規則 |
| `web/style.css` | 樣式 |
| `data/*.json` | 內容，見 [03-data.md](03-data.md) |
| `packer.py` | tkinter 打包工具 |
| `tools/` | 圖示、顏色更新、內容檢查、原始碼收錄 |

## 啟動參數

| 參數 | 作用 |
|---|---|
| 無 | 開桌面視窗，1320×860，最小 900×640 |
| `--browser` | 用預設瀏覽器開啟 |
| `--serve` | 只啟動伺服器並印出網址，測試用 |
| `--port N` | 指定連接埠 |

WebView2 無法使用時，會把原因寫進 `error.log`，然後改用瀏覽器開啟。

## API

所有 `/api/` 請求都要帶 `X-Token` 標頭。權杖每次啟動重新產生，寫進 `index.html` 的 `__TOKEN__` 位置。

| 方法與路徑 | 作用 | 錯誤 |
|---|---|---|
| GET `/api/content` | 合併後的全部內容 | 403 權杖或 Host 不對 |
| GET `/api/state` | 讀進度 | 同上 |
| POST `/api/state` | 存進度，內容必須是 JSON 物件 | 400 格式錯、413 超過 256 KB、500 寫入失敗 |
| POST `/api/open` | `{"url": …}`，用預設瀏覽器開啟 | 400 網址不在清單裡 |

`/api/open` 只接受 `guide.json` 來源和 `sites.json` 裡列出的網址。

## 安全設計

- 只聽本機位址，並檢查 `Host` 必須是 `127.0.0.1:連接埠`，防止 DNS rebinding。
- 靜態檔路徑解析後必須在 `web/` 之內。
- CSP 只允許自己的程式碼，圖片另外允許 `public-cdn.bblmw.com` 和 `wiki.bambulab.com`。
- 前端用 DOM 節點組畫面，不把資料當 HTML 插入。

## 資料合併

`load_content()` 依序做這些事：

1. 讀 `guide.json`，再把網站、材料、顏色掛到 `sites`、`materials`、`colors`。
2. 把 `colors_shop.json` 的新色接在官方顏色後面。色號已經在官方檔的就略過。
3. 用 `color_aliases.json` 依色號換成常用中文名，加上 `alias` 清單。

## 進度存檔

位置是 `%LOCALAPPDATA%\P3CGuide\progress.json`。環境變數 `P3C_GUIDE_HOME` 可以改位置，測試時用來避開真實進度。

| 欄位 | 內容 |
|---|---|
| `tab` | 目前分頁 |
| `setup` | 開箱步驟的序號，從 0 起算 |
| `op`、`opStep` | 目前的日常操作與步驟 |
| `done` | 已完成的步驟，`{步驟代號: 1}` |
| `checks` | 確認項目，`{步驟代號: [true, false]}` |
| `desk` | 空間檢查輸入的寬、深、高 |
| `matMode` | `compat` 或 `color` |
| `slots` | 槽位規劃，`{槽號: {mat, color}}`，`color` 是 5 位數色號 |

寫入時先寫暫存檔再取代，中途關機不會弄壞舊檔。讀到壞檔時改名為 `progress.broken.json` 保留，再從空白開始。
