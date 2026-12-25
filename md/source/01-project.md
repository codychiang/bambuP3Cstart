# 原始碼：專案設定與批次檔

由 `tools/md_source.py write` 產生，不要手改。還原方法見 [md/README.md](../README.md)。

## .gitignore

<!-- file: .gitignore sha256=452440cf98987ddc7c1f3282c1ba74882757734a57dc4a0048f4d56cfa94585d -->
````text
.venv/
build/
dist/
__pycache__/
*.exe
````

## .gitattributes

<!-- file: .gitattributes sha256=495492009fe11c5a3d506bc1686db3f89c1f3b55dafac0b0cb07e26e1ebc6b72 -->
````text
* text=auto
*.bat text eol=crlf
*.png binary
*.ico binary
*.md text eol=lf
````

## PC3control.code-workspace

<!-- file: PC3control.code-workspace sha256=69e7b37e2ebdaf8fc313bf6cb74882fed65895e5f853736e65759bafb333bc6b no-final-newline -->
````text
{
	"folders": [
		{
			"path": "."
		}
	],
	"settings": {}
}
````

## README.md

<!-- file: README.md sha256=f2cdc007ab2e2590e851de44bfdbc5643e3a7fab1b4d7ed1dee2ff0f690827b8 -->
````markdown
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
````

## requirements.txt

<!-- file: requirements.txt sha256=e46ca4cbabd33f4ff13d452f550fc1db871fa894c6f4feea7130ead34709f8aa -->
````text
pywebview==6.2.1
pyinstaller==6.22.3
pillow==13.0.0
zhconv==1.4.3
````

## assets/version.txt

<!-- file: assets/version.txt sha256=bb9531a0ca179b1c8f03bd5f6426736ff354adcea84fbf04f5ce3cddf9c6262a -->
````text
VSVersionInfo(
  ffi=FixedFileInfo(filevers=(1,0,0,0), prodvers=(1,0,0,0), mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0,0)),
  kids=[
    StringFileInfo([StringTable('040404B0', [
      StringStruct('FileDescription', 'P3C 上機嚮導'),
      StringStruct('FileVersion', '1.0.0'),
      StringStruct('ProductName', 'P3C 上機嚮導'),
      StringStruct('ProductVersion', '1.0.0'),
      StringStruct('OriginalFilename', 'P3CGuide.exe')])]),
    VarFileInfo([VarStruct('Translation', [1028, 1200])])
  ]
)
````

## setup.bat

<!-- file: setup.bat sha256=c46b9cdd03d74e0827a5b36eb0c7da9b68fb82acd13a41bdcbc7010151c2487e -->
````bat
@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
  py -3 -m venv .venv || python -m venv .venv || goto :fail
)
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -r requirements.txt || goto :fail
echo Setup complete.
exit /b 0
:fail
echo Setup failed.
exit /b 1
````

## start.bat

<!-- file: start.bat sha256=bf56356fa8ca49d89f44fa3dc0ef3dc4a77971fc6c55490e2342e561c3ddbfea -->
````bat
@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\pythonw.exe call setup.bat || exit /b 1
start "" .venv\Scripts\pythonw.exe app.py
````

## build.bat

<!-- file: build.bat sha256=2ef224ffcbe004906959c0cf185de44ea072d92f6bb33c5482a886c0ded576a9 -->
````bat
@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe call setup.bat || exit /b 1
.venv\Scripts\python.exe tools\make_icon.py || exit /b 1
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --onefile --windowed --name P3CGuide --icon "%~dp0assets\app.ico" --version-file "%~dp0assets\version.txt" --add-data "%~dp0web;web" --add-data "%~dp0data;data" --specpath build app.py
````

## pack.bat

<!-- file: pack.bat sha256=6f28a46aa4ab79d91755994f20c46e1be02b11cd1350547568f594ac1a9935bb -->
````bat
@echo off
cd /d "%~dp0"
if not exist P3CPacker.exe (
  echo P3CPacker.exe not found. Building it first, please wait...
  if not exist .venv\Scripts\python.exe call setup.bat || goto :fail
  if not exist assets\packer.ico .venv\Scripts\python.exe tools\make_icon.py || goto :fail
  call tools\build_packer.bat || goto :fail
)
start "" "%~dp0P3CPacker.exe"
exit /b 0
:fail
echo Failed to build P3CPacker.exe.
pause
exit /b 1
````

## tools/build_packer.bat

<!-- file: tools/build_packer.bat sha256=7fe3fc2d40f0ef3a07dccceb298f530223ff286a1fc4f0b4f97f7b5434f99803 -->
````bat
@echo off
cd /d "%~dp0.."
.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name P3CPacker --icon "%CD%\assets\packer.ico" --add-data "%CD%\assets\packer.ico;assets" --specpath build --workpath build\packer --distpath . packer.py
````
