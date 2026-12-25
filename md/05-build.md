# 安裝與打包

需要 Windows 10 或 11、Python 3，以及第一次安裝時的網路。執行時需要 WebView2，Windows 11 內建。

## 批次檔

| 檔案 | 作用 |
|---|---|
| `start.bat` | 從原始碼執行。沒有 `.venv` 會先安裝 |
| `setup.bat` | 建立 `.venv`，安裝 `requirements.txt` |
| `pack.bat` | 開啟圖形化打包工具。沒有 `P3CPacker.exe` 會先做一個 |
| `build.bat` | 命令列打包，產出 `dist\P3CGuide.exe` |
| `tools\build_packer.bat` | 重做 `P3CPacker.exe`，改了 `packer.py` 才需要 |

## 套件

版本鎖在 `requirements.txt`。

| 套件 | 版本 | 用途 |
|---|---|---|
| pywebview | 6.2.1 | 桌面視窗 |
| pyinstaller | 6.22.3 | 打包 |
| pillow | 13.0.0 | 產生圖示 |
| zhconv | 1.4.3 | 更新顏色時簡轉繁 |

## 打包工具

`P3CPacker.exe` 要放在專案根目錄。它依序執行：準備環境、安裝套件、檢查內容與測試、打包、放到 `dist`。

- 可以中途取消，只會結束它自己啟動的程序。
- 新 exe 先做在 `build\out`，成功才取代舊的。
- `P3CGuide.exe` 開著時不能取代，會提示先關閉。
- 加 `--start` 參數會自動開始打包。

## 圖示

`tools\make_icon.py` 用同一份圖形定義產生所有檔案。嚮導的圖案是掛架上三個打印頭，中間橙色那個被取下；打包工具的圖案是打印頭降進紙箱。

| 檔案 | 用途 |
|---|---|
| `assets\app.ico`、`packer.ico` | exe、工作列，含 16 到 256 px 共 10 種尺寸 |
| `assets\png\` | 16 到 1024 px 的 PNG |
| `assets\*.svg` | 向量版與黑白單色版 |
| `web\icons\` | 瀏覽器分頁、iOS、Android 圖示 |

24 px 以下改用簡化圖形，並對齊像素。

## 版本庫

`.venv`、`build`、`dist`、`__pycache__` 和 `*.exe` 不進版本庫，都能重新產生。`.gitattributes` 讓 bat 固定用 CRLF。
