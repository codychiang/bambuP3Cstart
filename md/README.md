# 專案紀錄

這個資料夾記錄 P3C 上機嚮導怎麼做出來的，並收錄全部原始碼。只剩這個資料夾，也能還原整個程式。

## 文件

| 檔案 | 內容 |
|---|---|
| [01-requirements.md](01-requirements.md) | 要做什麼、每次追加了什麼 |
| [02-architecture.md](02-architecture.md) | 程式結構、API、安全設計、存檔格式 |
| [03-data.md](03-data.md) | 每個資料檔的格式、來源與更新方法 |
| [04-ui.md](04-ui.md) | 七個分頁的行為、規則與視覺規格 |
| [05-build.md](05-build.md) | 安裝、執行、打包、圖示 |
| [06-testing.md](06-testing.md) | 測試方法與驗收清單 |
| [07-decisions.md](07-decisions.md) | 重要決定、踩過的坑、已知限制 |
| [source/](source/) | 全部原始碼與資料，由工具產生 |

## 從 md 還原程式

需要 Windows 10 或 11、Python 3（開發時用 3.14.5）和網路。

1. 打開 [source/03-tools.md](source/03-tools.md)，把第一個區塊 `tools/md_source.py` 的程式碼複製出來，存成 `md_source.py`，放在 `md` 資料夾旁邊（UTF-8 編碼）。
2. 在同一個位置開啟終端機，執行：

   ```bat
   py md_source.py restore P3C-restored
   cd P3C-restored
   setup.bat
   .venv\Scripts\python tools\make_icon.py
   .venv\Scripts\python tools\check_content.py
   .venv\Scripts\python -m unittest discover tests
   ```

3. 雙擊 `start.bat` 執行程式，或雙擊 `pack.bat` 打包成 exe。
4. 把 `md` 資料夾複製進還原好的專案，之後才能繼續用 `tools\md_source.py`。

每個檔案都附 SHA-256。內容損壞或目標資料夾不是空的，還原工具會停下來，不會寫入任何檔案。

不用工具也可以：`source/` 裡每個標題就是檔案路徑，照著建立檔案、貼上內容即可。`.bat` 要存成 CRLF 換行。

圖示檔（PNG、ICO、SVG）沒有收錄，因為 `make_icon.py` 會重新產生。用鎖定的 Pillow 版本時，結果和原檔完全相同。步驟圖也不在專案裡，程式執行時從官方網站載入。

## 改完程式後

```bat
.venv\Scripts\python tools\md_source.py write
```

這會更新 `source/`。新增的檔案要先加進 `tools/md_source.py` 的 `GROUPS`，否則會提示「沒有收錄」。01 到 07 的說明文件要自己改。
