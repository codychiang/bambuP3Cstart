# P3C 上機嚮導

Bambu Lab P3C 的開箱、首印與日常操作精靈。Python 本機伺服器 + HTML/JS 介面，用 WebView2 開成 Windows 視窗。
這是獨立整理工具，不是 Bambu Lab 官方產品。

## 使用

- 直接用：雙擊 `dist\P3CGuide.exe`，不需要安裝 Python。
- 從原始碼執行：雙擊 `start.bat`。第一次會自動建立 `.venv` 並安裝套件。
- 重新打包：雙擊 `pack.bat`（會開啟 `P3CPacker.exe`），按「開始打包」，產出 `dist\P3CGuide.exe`。它要留在專案資料夾裡。也可以用命令列版 `build.bat`。
- 改了 `packer.py` 才需要執行 `tools\build_packer.bat` 重做打包工具。

進度存在 `%LOCALAPPDATA%\P3CGuide\progress.json`。步驟圖從官方網站連線載入，離線時只顯示文字。

## 檔案

| 路徑 | 內容 |
|---|---|
| `app.py` | 伺服器、進度存檔、視窗 |
| `packer.py` | 圖形化打包工具 |
| `web/` | 介面 |
| `data/guide.json` | 所有步驟、排解與來源。要改內容只改這裡 |
| `data/materials.json` | 官方耗材相容表 |
| `data/colors.json` | 官方耗材顏色。執行 `.venv\Scripts\python tools\update_colors.py` 可從官方更新 |
| `data/sites.json` | 「網站與商城」頁的清單 |
| `data/colors_shop.json` | 官方色碼檔還沒收錄、只在中國官方商城看到的新色 |
| `data/color_aliases.json` | 顏色的中文常用名與別名，用色號對應。要加別名改這裡，更新官方顏色時不會被蓋掉 |
| `assets/` | 圖示成品：ICO、SVG、各尺寸 PNG、單色版。改圖形請改 `tools/make_icon.py` |
| `requirements.txt` | 鎖定版本的套件 |
| `tools/check_content.py` | 內容檢查，加 `--online` 會測試圖片與連結 |
| `tests/` | `.venv\Scripts\python -m unittest discover tests` |
| `tools/md_source.py` | 把原始碼收進 `md/source/`，或從 md 還原專案 |
| `md/` | 專案紀錄與完整原始碼。還原方法見 [md/README.md](md/README.md) |
