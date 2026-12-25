# 原始碼：介面

由 `tools/md_source.py write` 產生，不要手改。還原方法見 [md/README.md](../README.md)。

## web/index.html

<!-- file: web/index.html sha256=fe0a505108f8778ce99bf5a87da145f3ce0dad9090be866b0386d877c13cd7f1 -->
````html
<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="token" content="__TOKEN__">
<title>P3C 上機嚮導</title>
<meta name="theme-color" content="#20282C">
<link rel="icon" href="icons/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header class="top">
  <p class="brand"><img src="icons/icon.svg" alt="" width="30" height="30"><b>P3C</b> 上機嚮導</p>
  <nav id="tabs" aria-label="主選單"></nav>
</header>
<main id="view" tabindex="-1"></main>
<dialog id="zoom" aria-label="放大圖片"><button type="button" class="zoom-x">關閉</button><img alt=""><p></p></dialog>
<div id="toast" role="status" aria-live="polite"></div>
<noscript>這個程式需要 JavaScript。</noscript>
<script src="app.js"></script>
</body>
</html>
````

## web/manifest.webmanifest

<!-- file: web/manifest.webmanifest sha256=876aeb8b97dcbbb09dddcead40b0d1d8cffc9c3dad2e2b42d0c51e127893ca67 -->
````text
{
  "name": "P3C 上機嚮導",
  "short_name": "P3C 嚮導",
  "lang": "zh-Hant",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#E6E9EA",
  "theme_color": "#20282C",
  "icons": [
    {"src": "icons/icon.svg", "sizes": "any", "type": "image/svg+xml"},
    {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
    {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
````

## web/style.css

<!-- file: web/style.css sha256=4b597ded14160a75a15ded1c5ab195bd2da3c637a34036cc7ee2a2bd5f077618 -->
````css
/* 色彩取自 P3C 本體：機殼灰、機腔深灰、泊位掛鉤橙 */
:root {
  --shell: #e6e9ea;
  --panel: #fafbfb;
  --line: #c9cfd1;
  --ink: #20282c;
  --mute: #566168;
  --hook: #f47b20;
  --hook-deep: #dc6710;
  --stop: #b3261e;
  --stop-bg: #fbe9e7;
  --care-bg: #fdf0dc;
  --tip-bg: #dbe1e3;
  --ok: #1d7443;
  --num: Bahnschrift, "DIN Alternate", "Microsoft JhengHei UI", sans-serif;
  color-scheme: light;
}
* { box-sizing: border-box; }
[hidden] { display: none !important; }
html { background: var(--shell); }
body {
  margin: 0; min-height: 100vh; display: flex; flex-direction: column;
  color: var(--ink); font: 16px/1.7 "Microsoft JhengHei UI", "Noto Sans TC", "PingFang TC", sans-serif;
}
button, input { font: inherit; color: inherit; }
button { cursor: pointer; }
h1, h2, h3, p, ol, ul, figure, fieldset { margin: 0; padding: 0; border: 0; }
h1 { font-size: 30px; line-height: 1.3; font-weight: 700; text-wrap: balance; }
h2 { font-size: 16px; font-weight: 700; }
:focus-visible { outline: 3px solid var(--hook); outline-offset: 2px; }
main:focus { outline: none; }

/* 頂部 */
.top { display: flex; align-items: center; gap: 32px; padding: 0 28px; background: var(--ink); color: #eef1f2; flex-wrap: wrap; }
.brand { display: flex; align-items: center; font-size: 17px; white-space: nowrap; padding: 9px 0; }
.brand img { margin-right: 10px; }
.brand b { font: 600 22px/1 var(--num); margin-right: 4px; }
#tabs { display: flex; flex-wrap: wrap; }
#tabs button { background: none; border: 0; border-bottom: 3px solid transparent; padding: 13px 16px 10px; color: #b9c3c7; }
#tabs button:hover { color: #fff; }
#tabs button[aria-current] { color: #fff; border-color: var(--hook); }

main { flex: 1; display: flex; flex-direction: column; width: 100%; max-width: 1440px; margin: 0 auto; }

/* 掛架 */
.rack { display: grid; grid-template-columns: repeat(7, 1fr); margin: 0 28px; position: relative; }
.rack::before { content: ""; position: absolute; left: 0; right: 0; top: 24px; height: 12px; border-radius: 6px; background: #3a454a; }
.dock { position: relative; background: none; border: 0; padding: 0 4px 10px; display: grid; justify-items: center; gap: 1px; }
.tube { width: 6px; height: 30px; background: linear-gradient(to top, transparent calc(100% - var(--p)), var(--c) 0), #b4bcbf; }
.tool { position: relative; z-index: 1; display: grid; justify-items: center; margin-top: -10px; transition: transform .28s cubic-bezier(.3, 1.3, .6, 1); }
.tool i { width: 38px; height: 36px; border-radius: 6px 6px 4px 4px; background: #5d696f; color: #fff; font: 600 19px/31px var(--num); text-align: center; border-top: 5px solid var(--hook); }
.tool em { width: 18px; height: 8px; background: #5d696f; clip-path: polygon(0 0, 100% 0, 68% 100%, 32% 100%); }
.dock.full .tool i, .dock.full .tool em { background: var(--c); }
.dock.active .tool { transform: translateY(7px); }
.dock.active .tool i, .dock.active .tool em { background: var(--ink); }
.dock-t { margin-top: 9px; font-size: 14px; line-height: 1.35; color: var(--mute); }
.dock.active .dock-t { color: var(--ink); font-weight: 700; }
.dock:hover .dock-t { color: var(--ink); text-decoration: underline; text-underline-offset: 4px; }
.dock-n { font: 13px/1.2 var(--num); color: var(--mute); }

/* 播放器 */
.player { flex: 1; display: grid; grid-template-columns: minmax(0, 1.12fr) minmax(0, 1fr); align-content: start; gap: 0 36px; padding: 18px 28px 0; }
.player.noimg { grid-template-columns: minmax(0, 780px); justify-content: center; }
.gallery { position: sticky; top: 18px; align-self: start; padding-bottom: 20px; }
.shot { display: grid; place-items: center; width: 100%; aspect-ratio: 3 / 2; max-height: calc(100vh - 330px); min-height: 260px; padding: 0; border: 0; border-radius: 10px; overflow: hidden; background: #171d20; cursor: zoom-in; }
.shot img { width: 100%; height: 100%; object-fit: contain; min-height: 0; transition: opacity .15s; }
.shot.loading img { opacity: .25; }
.imgfail { color: #eef1f2; padding: 24px; }
.under { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-top: 10px; }
figcaption { font-weight: 700; padding-top: 3px; }
.thumbs { display: flex; flex-shrink: 0; gap: 4px; }
.thumbs button { width: 34px; height: 34px; border: 1px solid var(--line); border-radius: 6px; background: var(--panel); font: 16px/1 var(--num); }
.thumbs button:hover { border-color: var(--ink); }
.thumbs button[aria-pressed="true"] { background: var(--ink); border-color: var(--ink); color: #fff; }
.credit { color: var(--mute); font-size: 13px; }

.text { padding-bottom: 28px; }
.label { font: 600 16px/1.4 var(--num); color: var(--mute); display: flex; align-items: center; gap: 9px; margin-bottom: 6px; }
.label::before { content: ""; width: 14px; height: 14px; border-radius: 50%; background: var(--c); }
.goal { margin-top: 8px; font-size: 18px; color: var(--mute); text-wrap: pretty; }
.do { list-style: none; counter-reset: n; margin-top: 18px; }
.do li { counter-increment: n; position: relative; padding: 9px 0 9px 40px; border-top: 1px solid var(--line); text-wrap: pretty; }
.do li::before { content: counter(n); position: absolute; left: 6px; font: 600 19px/27px var(--num); color: var(--mute); }
.note { display: flex; gap: 12px; margin-top: 10px; padding: 11px 14px; border-radius: 8px; background: var(--tip-bg); }
.note b { flex-shrink: 0; }
.note.care { background: var(--care-bg); }
.note.care b { color: #8a4a00; }
.note.stop { background: var(--stop-bg); }
.note.stop b { color: var(--stop); }

.checks { margin-top: 18px; background: var(--panel); border-radius: 8px; padding: 12px 16px 8px; }
.checks legend { float: left; width: 100%; font-weight: 700; margin-bottom: 4px; }
.checks label { clear: both; display: flex; gap: 12px; align-items: flex-start; padding: 7px 0; cursor: pointer; }
.checks input { flex-shrink: 0; width: 22px; height: 22px; margin: 3px 0 0; accent-color: var(--ok); }
.checks input:checked + span { color: var(--mute); }

.refs { margin-top: 24px; }
.refs h2 { font-size: 15px; color: var(--mute); margin-bottom: 2px; }
.src { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; padding: 7px 0; border-bottom: 1px solid var(--line); color: #0b5a8a; text-decoration: none; }
.src span { text-decoration: underline; text-underline-offset: 3px; text-decoration-color: #0b5a8a55; }
.src:hover span { text-decoration-color: currentColor; }
.src small { color: var(--mute); text-align: right; flex-shrink: 0; max-width: 46%; }
.src.k-video span::before { content: "▶"; display: inline-block; font-size: 11px; margin-right: 6px; }

.bar { grid-column: 1 / -1; position: sticky; bottom: 0; z-index: 2; margin: 0 -28px; padding: 12px 28px; display: flex; align-items: center; gap: 16px; background: var(--shell); border-top: 1px solid var(--line); }
.next-hint { margin-left: auto; color: var(--stop); font-weight: 700; }
.shake { animation: shake .35s; }
@keyframes shake { 25% { transform: translateX(-6px); } 75% { transform: translateX(6px); } }
.btn { border: 1px solid #98a3a8; border-radius: 8px; background: var(--panel); padding: 8px 18px; min-height: 44px; }
.btn:hover:not(:disabled) { border-color: var(--ink); }
.btn.primary { background: var(--hook); border-color: var(--hook); font-weight: 700; padding: 10px 26px; }
.btn.primary:hover:not(:disabled) { background: var(--hook-deep); border-color: var(--hook-deep); }
.btn:disabled { cursor: not-allowed; background: #d3d9db; border-color: #d3d9db; color: #5b666c; }

/* 空間檢查 */
.fit { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px 12px; margin-top: 16px; padding: 14px 16px; background: var(--panel); border-radius: 8px; }
.fit label { font-size: 14px; }
.fit input, .find input { width: 100%; height: 44px; padding: 0 12px; border: 1px solid #98a3a8; border-radius: 8px; background: #fff; }
.fit output { grid-column: 1 / -1; }
.fit output.ok { color: var(--ok); font-weight: 700; }
.fit output.bad { color: var(--stop); font-weight: 700; }

/* 一般頁面 */
.page { width: 100%; max-width: 1080px; margin: 0 auto; padding: 32px 28px 56px; }
.lead { margin-top: 8px; color: var(--mute); max-width: 44em; }
.opgroup { margin-top: 28px; }
.oplist { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; margin-top: 10px; }
.op { display: grid; grid-template-columns: 1fr auto; gap: 2px 12px; text-align: left; padding: 16px 18px; border: 1px solid var(--line); border-radius: 10px; background: var(--panel); }
.op:hover { border-color: var(--ink); }
.op b { font-size: 19px; display: flex; align-items: center; gap: 10px; }
.op b::before { content: ""; width: 14px; height: 14px; border-radius: 50%; background: var(--c); flex-shrink: 0; }
.op span { color: var(--mute); grid-column: 1; padding-left: 24px; }
.op small { grid-column: 2; grid-row: 1; font: 15px/1.9 var(--num); color: var(--mute); }
.crumbs { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; padding: 14px 28px 0; }
.crumb { border: 0; background: none; padding: 9px 12px; border-radius: 8px; color: var(--mute); }
.crumb:hover { color: var(--ink); background: #d8dddf; }
.crumb[aria-current] { color: var(--ink); font-weight: 700; background: #d8dddf; }

.find { display: flex; flex-wrap: wrap; gap: 8px; margin: 18px 0; }
.find input { flex: 1 1 260px; width: auto; }
.mat { display: grid; grid-template-columns: 200px 1fr 1.5fr; gap: 8px 24px; padding: 14px 0; border-top: 1px solid var(--line); }
.mat h2 { font-size: 17px; }
.mat h3 { font-size: 13px; font-weight: 400; color: var(--mute); }
.chips { display: flex; flex-wrap: wrap; gap: 5px; }
.chip { padding: 2px 9px; border-radius: 6px; font-size: 14px; background: #d5eadd; color: #0f4b2a; }
.chip small { margin-left: 5px; font-size: 12px; }
.chip.r2 small { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
.chip.r1 { background: #fbe3bd; color: #6b3a00; }
.chip.r0 { background: #dde1e3; color: #5b666c; }
.none, .empty { color: var(--mute); }

.fix { margin-top: 10px; background: var(--panel); border-radius: 10px; padding: 0 18px; border: 1px solid var(--line); }
.lead + .fix { margin-top: 22px; }
.fix summary { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; padding: 14px 0; font-weight: 700; font-size: 17px; cursor: pointer; list-style: none; }
.fix summary::before { content: "＋"; color: var(--mute); }
.fix[open] summary::before { content: "－"; }
.fix summary span { flex: 1; }
.fix summary small { font-weight: 400; font-size: 14px; color: var(--mute); }
.fix.stop summary small { color: var(--stop); font-weight: 700; }
.fix .refs { margin: 14px 0 18px; }

.srcgroup { margin-top: 32px; }
.srcgroup ul { list-style: none; }
.srcgroup li { padding: 6px 0 10px; border-bottom: 1px solid var(--line); }
.srcgroup li .src { border: 0; padding-bottom: 0; }
.srcgroup p { color: var(--mute); max-width: 48em; }
.srcgroup p + p { margin-top: 14px; }

#zoom { border: 0; padding: 0; margin: auto; background: none; color: #fff; max-width: 96vw; max-height: 96vh; }
#zoom::backdrop { background: rgb(15 20 22 / .92); }
#zoom img { display: block; max-width: 94vw; max-height: 82vh; margin: auto; border-radius: 6px; }
#zoom p { text-align: center; padding: 10px; }
.zoom-x { display: block; margin: 0 0 10px auto; border: 0; border-radius: 8px; padding: 9px 18px; background: #eef1f2; color: var(--ink); }
#toast { position: fixed; left: 50%; bottom: 90px; transform: translateX(-50%); z-index: 9; background: var(--ink); color: #fff; padding: 11px 20px; border-radius: 8px; visibility: hidden; opacity: 0; transition: opacity .2s; max-width: 90vw; }
#toast.on { visibility: visible; opacity: 1; }

@media (max-width: 860px) {
  .top { padding: 0 16px; gap: 0 20px; }
  #tabs button { padding: 10px 10px 8px; }
  .rack { margin: 0 8px; }
  .dock-t { font-size: 12px; }
  .player, .player.noimg { grid-template-columns: minmax(0, 1fr); padding: 16px 16px 0; }
  .gallery { position: static; }
  .shot { max-height: 46vh; min-height: 0; }
  .bar { margin: 0 -16px; padding: 10px 16px; }
  .mat { grid-template-columns: 1fr; }
  .page { padding: 24px 16px 48px; }
  .src { flex-wrap: wrap; gap: 0 12px; }
  .src small { max-width: none; text-align: left; }
}
@media (max-width: 560px) {
  .dock-t { display: none; }
  .dock-n { margin-top: 9px; }
  h1 { font-size: 25px; }
  .btn.primary { padding: 10px 14px; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; animation: none !important; } }

/* 顏色與槽位 */
select { height: 44px; padding: 0 10px; border: 1px solid #98a3a8; border-radius: 8px; background: #fff; font: inherit; color: inherit; max-width: 100%; }
.seg { display: inline-flex; margin-top: 14px; border: 1px solid #98a3a8; border-radius: 8px; overflow: hidden; background: var(--panel); }
.seg button { border: 0; background: none; padding: 9px 20px; }
.seg button[aria-pressed="true"] { background: var(--ink); color: #fff; }
.strip { grid-column: 2 / -1; justify-self: start; display: flex; flex-wrap: wrap; align-items: center; gap: 4px; padding: 4px 0; border: 0; background: none; text-align: left; }
.strip i, .sw, .spool { border: 1px solid rgb(32 40 44 / .28); }
.strip i { width: 20px; height: 20px; border-radius: 4px; }
.strip span { margin-left: 6px; color: #0b5a8a; font-size: 14px; text-decoration: underline; text-underline-offset: 3px; }
.fams { display: flex; flex-wrap: wrap; gap: 6px; }
.fams button { border: 1px solid var(--line); border-radius: 8px; background: var(--panel); padding: 5px 13px; min-height: 36px; }
.fams button:hover { border-color: var(--ink); }
.fams button[aria-pressed="true"] { background: var(--ink); border-color: var(--ink); color: #fff; }
.nearest { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-top: 16px; padding: 12px 16px; border-radius: 10px; background: var(--panel); }
.nearest input[type="color"] { width: 56px; height: 44px; padding: 3px; border: 1px solid #98a3a8; border-radius: 8px; background: #fff; cursor: pointer; }
.hexin { width: 130px; height: 44px; padding: 0 12px; border: 1px solid #98a3a8; border-radius: 8px; background: #fff; font-family: var(--num); }
.err { color: var(--stop); }
.count { margin: 18px 0 0; font-weight: 700; }
.colgroup h2 { margin: 22px 0 8px; font-size: 18px; }
.colgroup h2 small { margin-left: 8px; font-weight: 400; color: var(--mute); }
.colors { list-style: none; display: grid; grid-template-columns: repeat(auto-fill, minmax(236px, 1fr)); gap: 10px; margin-top: 10px; }
.color { display: grid; grid-template-columns: 76px 1fr; border-radius: 10px; overflow: hidden; background: var(--panel); border: 1px solid var(--line); }
.color .sw { border-width: 0 1px 0 0; }
.color > div { padding: 9px 12px; min-width: 0; line-height: 1.45; }
.color b, .color .en, .color small { display: block; overflow-wrap: anywhere; }
.color .en { font-size: 14px; }
.aka { font-weight: 400; color: var(--mute); }
.color small { font-size: 13px; color: var(--mute); }
.hex button { border: 0; background: none; padding: 2px 0; margin-right: 10px; font: 16px/1.4 var(--num); color: #0b5a8a; text-decoration: underline; text-underline-offset: 3px; }
.plan { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); gap: 28px; margin-top: 22px; align-items: start; }
.slots { padding: 14px 16px 16px; border-radius: 12px; background: #d3d9db; }
.slots h2 { font-size: 14px; font-weight: 400; color: var(--mute); }
.slots h2:nth-of-type(2) { margin-top: 12px; }
.slotrow { display: flex; justify-content: center; gap: 10px; }
.slot { flex: 0 1 25%; min-width: 0; display: grid; justify-items: center; padding: 10px 4px; border: 2px solid transparent; border-radius: 10px; background: var(--panel); line-height: 1.35; position: relative; }
.slot:hover { border-color: #98a3a8; }
.slot[aria-pressed="true"] { border-color: var(--hook); }
.slot b { position: absolute; top: 6px; left: 10px; font: 600 17px/1.2 var(--num); }
.slot > span:not(.spool), .slot small { max-width: 100%; text-align: center; overflow-wrap: anywhere; font-size: 14px; }
.slot small { font-size: 13px; color: var(--mute); }
.spool { width: 58px; height: 58px; margin-bottom: 6px; border-radius: 50%; background: #d3d9db; -webkit-mask: radial-gradient(circle, transparent 10px, #000 11px); mask: radial-gradient(circle, transparent 10px, #000 11px); }
.planbtns { display: flex; gap: 8px; margin-top: 12px; }
.advice { margin-top: 6px; }
.allok { margin-top: 10px; color: var(--ok); font-weight: 700; }
.editor { padding: 14px 16px; border-radius: 12px; background: var(--panel); }
.editor h2 { font-size: 19px; margin-bottom: 6px; }
.editor select { display: block; width: 100%; }
.pick { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 4px; margin-top: 12px; max-height: 460px; overflow-y: auto; }
.pick button { display: flex; align-items: center; gap: 9px; padding: 5px 7px; border: 2px solid transparent; border-radius: 8px; background: none; text-align: left; line-height: 1.3; }
.pick button:hover { background: var(--shell); }
.pick button[aria-pressed="true"] { border-color: var(--hook); }
.pick .sw { flex-shrink: 0; width: 34px; height: 34px; border-radius: 6px; }
.pick small { display: block; color: var(--mute); }
@media (max-width: 860px) {
  .plan { grid-template-columns: minmax(0, 1fr); }
  .strip { grid-column: 1; }
  .slots { padding: 10px; }
  .slotrow { gap: 6px; }
}

/* 網站與商城 */
.sitegroup { margin-top: 30px; }
.sitegroup ul { list-style: none; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 290px), 1fr)); gap: 12px; margin-top: 12px; padding: 0; }
.sitegroup li { display: flex; flex-direction: column; padding: 14px 16px; border: 1px solid var(--line); border-radius: 10px; background: var(--panel); }
.sitegroup h3 { font-size: 17px; }
.sitegroup li p { margin: 2px 0 10px; color: var(--mute); font-size: 15px; }
.sitegroup li div { display: flex; flex-wrap: wrap; gap: 8px; margin-top: auto; }
.sitegroup a { min-height: 40px; padding: 7px 14px; border: 1px solid #98a3a8; border-radius: 8px; color: #0b5a8a; text-decoration: none; }
.sitegroup a:hover { border-color: #0b5a8a; text-decoration: underline; }
````

## web/app.js

<!-- file: web/app.js sha256=c46ff6bad434cd3a52f145757e08b1042c951718d3b35b5aa243350c1356f173 -->
````javascript
"use strict";

const TOKEN = document.querySelector('meta[name="token"]').content;
const $ = (sel, root = document) => root.querySelector(sel);
const view = $("#view");

const TABS = [
  ["setup", "開箱上機"],
  ["ops", "日常操作"],
  ["mat", "材料與顏色"],
  ["slots", "AMS 槽位規劃"],
  ["fix", "疑難排解"],
  ["sites", "網站與商城"],
  ["src", "資料來源"],
];
const KINDS = [
  ["manual", "官方說明書與 Wiki"],
  ["video", "開箱與教學影片"],
  ["forum", "官方論壇的車主經驗"],
  ["review", "評測與第三方教學"],
  ["shop", "官方商城與經銷商（顏色名稱）"],
  ["software", "軟體與支援"],
];
const NOTE = { stop: "注意", care: "小心", tip: "提示" };

let G; // 內容
let S = { tab: "setup", setup: 0, op: null, opStep: 0, done: {}, checks: {}, desk: {}, matMode: "compat", slots: {} };
let steps = []; // 攤平後的開箱步驟：{ch, ci, si, step}

/* ---------- 工具 ---------- */
function h(tag, props = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k.startsWith("aria-") && typeof v === "boolean") { el.setAttribute(k, String(v)); continue; }
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "style") el.style.cssText = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) if (kid != null && kid !== false) el.append(kid);
  return el;
}

function api(path, body) {
  return fetch(path, {
    method: body ? "POST" : "GET",
    headers: { "X-Token": TOKEN, "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  }).then((r) => {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  });
}

let saving = Promise.resolve();
function save() {
  const snap = JSON.parse(JSON.stringify(S));
  saving = saving.then(() => api("/api/state", snap)).catch(() => toast("進度沒有存成功。請確認磁碟空間後再試一次。"));
}

let toastTimer;
function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove("on"), 4000);
}

function imgUrl(ref) {
  const i = ref.indexOf("/");
  return G.imgBase[ref.slice(0, i)] + ref.slice(i + 1);
}

function openLink(e, url) {
  e.preventDefault();
  api("/api/open", { url }).catch(() => toast("無法開啟瀏覽器。網址：" + url));
}

function link(id, cls = "src") {
  const s = G.sources[id];
  return h("a", { class: `${cls} k-${s.k}`, href: s.u, target: "_blank", rel: "noreferrer", onclick: (e) => openLink(e, s.u) },
    h("span", {}, s.t), h("small", {}, `${s.by}・${s.lang}`));
}

function setTab(tab) {
  S.tab = tab;
  save();
  render();
  view.focus({ preventScroll: true });
  scrollTo(0, 0);
}

/* ---------- 進度 ---------- */
const checksLeft = (st) => (st.check || []).filter((_, i) => !(S.checks[st.id] || [])[i]).length;
const chapterDone = (ch) => ch.steps.every((s) => S.done[s.id]);

/* ---------- 掛架：七個泊位就是七個章節 ---------- */
function rack() {
  const cur = steps[S.setup];
  return h("nav", { class: "rack", "aria-label": "章節" },
    G.setup.map((ch, ci) => {
      const n = ch.steps.filter((s) => S.done[s.id]).length;
      const pct = Math.round((n / ch.steps.length) * 100);
      const active = ci === cur.ci;
      return h("button", {
        type: "button",
        class: "dock" + (active ? " active" : "") + (n === ch.steps.length ? " full" : ""),
        style: `--c:${ch.color};--p:${pct}%`,
        "aria-current": active ? "step" : null,
        "aria-label": `第 ${ci + 1} 章 ${ch.title}，完成 ${n} / ${ch.steps.length}`,
        onclick: () => goSetup(firstOpen(ci)),
      },
        h("span", { class: "tube", "aria-hidden": "true" }),
        h("span", { class: "tool", "aria-hidden": "true" }, h("i", {}, String(ci + 1)), h("em")),
        h("span", { class: "dock-t" }, ch.title),
        h("span", { class: "dock-n" }, `${n}/${ch.steps.length}`));
    }));
}

function firstOpen(ci) {
  const own = steps.map((s, i) => [s, i]).filter(([s]) => s.ci === ci);
  return (own.find(([s]) => !S.done[s.step.id]) || own[0])[1];
}

function goSetup(i) {
  S.setup = Math.max(0, Math.min(steps.length - 1, i));
  save();
  render();
  scrollTo(0, 0);
}

/* ---------- 步驟播放器（開箱與日常操作共用） ---------- */
function player({ step, label, color, videos, prev, next, nextLabel, prevLabel, onNext }) {
  const nextBtn = h("button", { type: "button", class: "btn primary", onclick: () => onNext() });
  const hint = h("p", { class: "next-hint", role: "status" });

  function refresh() {
    const left = checksLeft(step);
    nextBtn.disabled = left > 0;
    nextBtn.textContent = nextLabel;
    hint.textContent = left > 0 ? `還有 ${left} 項要確認` : "";
  }

  const checks = step.check && h("fieldset", { class: "checks" },
    h("legend", {}, "確認後才能繼續"),
    step.check.map((c, i) => h("label", {},
      h("input", {
        type: "checkbox", checked: (S.checks[step.id] || [])[i],
        onchange: (e) => {
          const a = S.checks[step.id] || (S.checks[step.id] = step.check.map(() => false));
          a[i] = e.target.checked;
          if (!a[i]) delete S.done[step.id];
          save();
          refresh();
        },
      }), h("span", {}, c))));

  const el = h("section", { class: "player" + (step.img ? "" : " noimg"), style: `--c:${color}` },
    step.img && gallery(step.img),
    h("div", { class: "text" },
      h("p", { class: "label" }, label),
      h("h1", {}, step.title),
      h("p", { class: "goal" }, step.goal),
      h("ol", { class: "do" }, step.do.map((d) => h("li", {}, d))),
      step.tool === "fit" && fitTool(),
      (step.notes || []).map(([lvl, t]) => h("p", { class: "note " + lvl }, h("b", {}, NOTE[lvl]), h("span", {}, t))),
      checks,
      h("div", { class: "refs" },
        h("h2", {}, "這一步的資料來源"),
        [...new Set([...step.src, ...(videos || [])])].map((id) => link(id)))),
    h("footer", { class: "bar" },
      h("button", { type: "button", class: "btn", disabled: !prev, onclick: prev || null }, prevLabel || "上一步"),
      hint,
      nextBtn));
  refresh();
  el.next = () => { if (!nextBtn.disabled) nextBtn.click(); else hint.classList.add("shake"), setTimeout(() => hint.classList.remove("shake"), 400); };
  el.prev = prev;
  return el;
}

function gallery(list) {
  let i = 0;
  const img = h("img", { alt: "", referrerpolicy: "no-referrer" });
  const cap = h("figcaption");
  const fail = h("p", { class: "imgfail", hidden: true }, "圖片載入失敗。請檢查網路，或點右側的官方來源看原圖。");
  const zoomBtn = h("button", { type: "button", class: "shot", "aria-label": "放大圖片", onclick: () => zoom(list[i]) }, img, fail);
  const thumbs = list.length > 1 && h("div", { class: "thumbs" },
    list.map(([, c], n) => h("button", { type: "button", "aria-label": `圖 ${n + 1}：${c}`, onclick: () => show(n) }, String(n + 1))));
  img.addEventListener("load", () => zoomBtn.classList.remove("loading"));
  img.addEventListener("error", () => { zoomBtn.classList.remove("loading"); img.hidden = true; fail.hidden = false; });
  function show(n) {
    i = n;
    img.hidden = false;
    fail.hidden = true;
    zoomBtn.classList.add("loading");
    img.src = imgUrl(list[n][0]);
    img.alt = list[n][1];
    cap.textContent = list[n][1];
    if (thumbs) [...thumbs.children].forEach((b, k) => b.setAttribute("aria-pressed", k === n));
  }
  show(0);
  return h("figure", { class: "gallery" }, zoomBtn, h("div", { class: "under" }, cap, thumbs),
    h("small", { class: "credit" }, "圖片：Bambu Lab Wiki，連線載入"));
}

function zoom([ref, cap]) {
  const d = $("#zoom");
  $("img", d).src = imgUrl(ref);
  $("img", d).alt = cap;
  $("p", d).textContent = cap;
  d.showModal();
}

/* ---------- 空間檢查 ---------- */
function fitTool() {
  const need = { w: [51.3, "寬"], d: [96, "深"], h: [121.2, "高"] };
  const out = h("output", { "aria-live": "polite" });
  const calc = () => {
    const vals = Object.keys(need).map((k) => [k, parseFloat(S.desk[k])]);
    if (vals.some(([, v]) => !(v > 0))) { out.className = ""; out.textContent = "填入三個尺寸，就會告訴你放不放得下。"; return; }
    const bad = vals.filter(([k, v]) => v < need[k][0]).map(([k, v]) => `${need[k][1]}少 ${(need[k][0] - v).toFixed(1)} cm`);
    out.className = bad.length ? "bad" : "ok";
    out.textContent = bad.length ? `空間不足：${bad.join("、")}。` : "放得下，符合官方建議空間。";
  };
  const el = h("div", { class: "fit" },
    Object.entries(need).map(([k, [min, name]]) => h("label", {}, `${name}（cm）`,
      h("input", { type: "number", min: 0, step: "0.1", inputmode: "decimal", placeholder: `至少 ${min}`, value: S.desk[k] ?? "",
        oninput: (e) => { S.desk[k] = e.target.value; calc(); }, onchange: save }))), out);
  calc();
  return el;
}

/* ---------- 各頁 ---------- */
let current; // 目前的播放器，給鍵盤操作用

function viewSetup() {
  const { ch, ci, si, step } = steps[S.setup];
  const nx = steps[S.setup + 1];
  current = player({
    step, color: ch.color, videos: si === 0 ? ch.videos : null,
    label: `${ci + 1}-${si + 1}　${ch.title}`,
    prev: S.setup > 0 ? () => goSetup(S.setup - 1) : null,
    nextLabel: nx ? `下一步：${nx.step.title}` : "完成，前往日常操作",
    onNext: () => {
      S.done[step.id] = 1;
      if (nx) goSetup(S.setup + 1);
      else setTab("ops");
    },
  });
  const upNext = steps[S.setup + 1];
  if (upNext && upNext.step.img) new Image().src = imgUrl(upNext.step.img[0][0]);
  return [rack(), current];
}

function viewOps() {
  const op = G.ops.find((o) => o.id === S.op);
  if (!op) {
    const groups = [...new Set(G.ops.map((o) => o.group))];
    return [h("div", { class: "page" }, h("h1", {}, "想做什麼？"),
      groups.map((g) => h("section", { class: "opgroup" }, h("h2", {}, g),
        h("div", { class: "oplist" }, G.ops.filter((o) => o.group === g).map((o) =>
          h("button", { type: "button", class: "op", style: `--c:${o.color}`, onclick: () => goOp(o.id, 0) },
            h("b", {}, o.title), h("span", {}, o.sum), h("small", {}, `${o.steps.length} 步`)))))))];
  }
  const i = Math.min(S.opStep, op.steps.length - 1);
  const nx = op.steps[i + 1];
  current = player({
    step: op.steps[i], color: op.color, videos: i === 0 ? op.videos : null,
    label: `${op.title}　${i + 1} / ${op.steps.length}`,
    prev: () => (i ? goOp(op.id, i - 1) : goOp(null, 0)),
    prevLabel: i ? "上一步" : "回到清單",
    nextLabel: nx ? `下一步：${nx.title}` : "完成，回到清單",
    onNext: () => (nx ? goOp(op.id, i + 1) : goOp(null, 0)),
  });
  return [h("div", { class: "crumbs" },
    h("button", { type: "button", class: "btn", onclick: () => goOp(null, 0) }, "所有操作"),
    op.steps.map((s, n) => h("button", { type: "button", class: "crumb", "aria-current": n === i ? "step" : null, onclick: () => goOp(op.id, n) }, s.title))), current];
}

function goOp(id, n) {
  // 日常操作每次重新開始，都要重新確認
  if (id && id !== S.op) for (const s of G.ops.find((o) => o.id === id).steps) delete S.checks[s.id];
  S.op = id;
  S.opStep = n;
  save();
  render();
  scrollTo(0, 0);
}

const HOT = ["0.2", "0.4", "0.6", "0.8", "0.4 高流量", "0.6 高流量", "0.8 高流量", "0.4", "0.6", "0.8"];
const FEED = ["AMS 上下料嘴", "AMS 直通口", "機背外掛"];
const RATE = ["不可用", "不推薦", "可用"];
let matQ = "";

function viewMat() {
  const modes = [["compat", "噴嘴與進料"], ["color", "顏色色卡"]];
  return [h("div", { class: "page" },
    h("h1", {}, S.matMode === "color" ? "官方耗材有哪些顏色？" : "這種材料要怎麼進料、用哪種噴嘴？"),
    h("div", { class: "seg", role: "group", "aria-label": "檢視方式" }, modes.map(([id, t]) =>
      h("button", { type: "button", "aria-pressed": S.matMode === id, onclick: () => { S.matMode = id; save(); render(); } }, t))),
    S.matMode === "color" ? colorPage() : compatPage())];
}

function compatPage() {
  const box = h("div", { class: "mats" });
  const draw = () => {
    const q = matQ.trim().toLowerCase();
    const hit = [...MATS.values()].filter((m) => m.name.toLowerCase().includes(q));
    box.replaceChildren(...(hit.length ? hit.map(matRow) : [h("p", { class: "empty" }, "找不到這個材料。試試 PLA、PETG、TPU、CF。")]));
  };
  draw();
  return [h("p", { class: "lead" }, "先選進料方式，再看噴嘴口徑。「不推薦」代表官方認為失敗風險較高。點色塊可以看該材料的所有顏色。"),
    h("div", { class: "find" }, h("input", { type: "search", "aria-label": "搜尋材料", placeholder: "輸入材料名稱，例如 PETG", value: matQ, oninput: (e) => { matQ = e.target.value; draw(); } }),
      ["PLA", "PETG", "ABS", "ASA", "TPU", "CF", "Support"].map((k) => h("button", { type: "button", class: "btn", onclick: (e) => { matQ = k; $("input", e.target.parentNode).value = k; draw(); } }, k))),
    box, h("div", { class: "refs" }, h("h2", {}, "資料來源"), link("w_compat"), link("c_codes"), link("w_tpu"), link("w_ext"))];
}

function matRow(m) {
  const chip = (name, v) => h("span", { class: "chip r" + v }, name, h("small", {}, RATE[v]));
  const none = () => h("p", { class: "none" }, "官方表格沒有列出");
  const fat = m.hot && m.hot.slice(7).some((v) => v);
  const from = fat ? 7 : 0;
  const hot = m.hot && m.hot.slice(from, fat ? 10 : 7);
  return h("article", { class: "mat" }, h("h2", {}, m.name),
    h("div", {}, h("h3", {}, "進料方式"), m.feed ? h("p", { class: "chips" }, m.feed.map((v, i) => chip(FEED[i], v))) : none()),
    h("div", {}, h("h3", {}, fat ? "2.85 mm 專用熱端（mm）" : "噴嘴口徑（mm）"),
      !hot ? none() : h("p", { class: "chips" }, hot.some((v) => v) ? hot.map((v, i) => chip(HOT[i + from], v)) : h("span", { class: "chip r0" }, "P3C 不支援"))),
    m.colors.length > 0 && h("button", { type: "button", class: "strip", "aria-label": `看 ${m.name} 的 ${m.colors.length} 種顏色`,
      onclick: () => { colF = { ...NOFILTER, mat: m.name }; S.matMode = "color"; save(); render(); scrollTo(0, 0); } },
      m.colors.map((c) => h("i", { style: swatch(c) })), h("span", {}, `${m.colors.length} 種顏色`)));
}

/* ---------- 顏色 ---------- */
const MATS = new Map(); // 材料名稱 → {name, hot, feed, colors}
const NOFILTER = { q: "", mat: "", fam: "", target: "" };
let colF = { ...NOFILTER };
const FAMS = ["紅", "橙", "黃", "綠", "藍", "紫", "粉", "棕", "黑", "灰", "白", "透明", "漸變與多色"];

function initMaterials() {
  for (const m of G.materials) MATS.set(m.name, { ...m, colors: [] });
  for (const c of G.colors.items) {
    let name = c.type;
    if (name === "PLA Basic" && c.kind === "gradient") name = "PLA Basic Gradient";
    if (name === "PLA Silk" && c.kind === "multi") name = "PLA Silk Dual Color";
    if (name === "TPU 75A (2.85mm)") name = "TPU 75A (2.85)";
    if (!MATS.has(name)) MATS.set(name, { name, hot: null, feed: null, colors: [] });
    c.mat = name;
    c.rgb = rgb(c.hex[0]);
    c.clear = c.hex.some((x) => x.slice(7) !== "FF");
    c.fam = family(c);
    MATS.get(name).colors.push(c);
  }
}

const rgb = (x) => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16));

function family(c) {
  if (c.kind !== "solid") return "漸變與多色";
  if (c.clear) return "透明";
  // 先信中文名稱（取最後一個色字，例如「灰藍」算藍），名稱沒有色字才用色碼判斷
  const word = c.zh.match(/[紅橙橘黃綠藍紫粉棕褐黑灰白](?!.*[紅橙橘黃綠藍紫粉棕褐黑灰白])/);
  if (word) return { 橘: "橙", 褐: "棕" }[word[0]] || word[0];
  const [r, g, b] = c.rgb.map((v) => v / 255);
  const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min, l = (max + min) / 2;
  if (l < 0.13) return "黑";
  if (min > 0.88) return "白";
  if (d < 0.1) return l > 0.9 ? "白" : l < 0.2 ? "黑" : "灰";
  let hue = max === r ? ((g - b) / d) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  hue = (hue * 60 + 360) % 360;
  const sat = d / max;
  if (hue >= 12 && hue < 50 && (max < 0.72 || (sat < 0.5 && max < 0.9))) return "棕";
  if ((hue >= 300 || hue < 20) && (hue < 345 && hue >= 300 ? l > 0.55 : l > 0.7)) return "粉";
  if (hue < 14 || hue >= 338) return "紅";
  if (hue < 40) return "橙";
  if (hue < 68) return "黃";
  if (hue < 168) return "綠";
  if (hue < 250) return "藍";
  return "紫";
}

function swatch(c) {
  const css = c.hex.map((x) => `rgb(${rgb(x).join(" ")} / ${c.hex.some((y) => y.slice(7) !== "FF") ? Math.max(0.12, parseInt(x.slice(7), 16) / 255) : 1})`);
  const n = css.length;
  const stops = c.kind === "multi" ? css.map((v, i) => `${v} ${(i / n) * 100}% ${((i + 1) / n) * 100}%`) : n > 1 ? css : [css[0], css[0]];
  const top = `linear-gradient(${c.kind === "multi" ? "90deg" : "135deg"}, ${stops.join(", ")})`;
  return `background: ${top}${c.clear ? ", repeating-conic-gradient(#c3c9cb 0 25%, #fff 0 50%) 0 0 / 14px 14px" : ""}`;
}

// CIEDE2000 色差
function lab(c) {
  const [r, g, b] = c.map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
  const f = (t) => (t > 216 / 24389 ? Math.cbrt(t) : ((24389 / 27) * t + 16) / 116);
  const x = f((0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047);
  const y = f(0.2126729 * r + 0.7151522 * g + 0.072175 * b);
  const z = f((0.0193339 * r + 0.119192 * g + 0.9503041 * b) / 1.08883);
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
}
function deltaE([L1, a1, b1], [L2, a2, b2]) {
  const rad = Math.PI / 180, { sin, cos, sqrt, hypot, abs, exp } = Math;
  const cm = ((hypot(a1, b1) + hypot(a2, b2)) / 2) ** 7;
  const g = 0.5 * (1 - sqrt(cm / (cm + 25 ** 7)));
  const p1 = (1 + g) * a1, p2 = (1 + g) * a2;
  const C1 = hypot(p1, b1), C2 = hypot(p2, b2);
  const hue = (b, a) => (a || b ? (Math.atan2(b, a) / rad + 360) % 360 : 0);
  const h1 = hue(b1, p1), h2 = hue(b2, p2);
  let dh = C1 * C2 ? h2 - h1 : 0;
  if (dh > 180) dh -= 360; else if (dh < -180) dh += 360;
  const dH = 2 * sqrt(C1 * C2) * sin((dh / 2) * rad);
  const L = (L1 + L2) / 2, C = (C1 + C2) / 2;
  let H = h1 + h2;
  if (C1 * C2) H = abs(h1 - h2) <= 180 ? H / 2 : (H < 360 ? H + 360 : H - 360) / 2;
  const T = 1 - 0.17 * cos((H - 30) * rad) + 0.24 * cos(2 * H * rad) + 0.32 * cos((3 * H + 6) * rad) - 0.2 * cos((4 * H - 63) * rad);
  const sL = 1 + (0.015 * (L - 50) ** 2) / sqrt(20 + (L - 50) ** 2), sC = 1 + 0.045 * C, sH = 1 + 0.015 * C * T;
  const rT = -2 * sqrt(C ** 7 / (C ** 7 + 25 ** 7)) * sin(60 * exp(-(((H - 275) / 25) ** 2)) * rad);
  const l = (L2 - L1) / sL, c = (C2 - C1) / sC, k = dH / sH;
  return sqrt(l * l + c * c + k * k + rT * c * k);
}
const closeness = (d) => (d < 2 ? "幾乎相同" : d < 5 ? "很接近" : d < 10 ? "有點差異" : "差異明顯");

function parseHex(t) {
  const m = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(t.trim());
  if (!m) return null;
  return ("#" + (m[1].length === 3 ? [...m[1]].map((x) => x + x).join("") : m[1])).toUpperCase();
}

function copy(text, msg) {
  const old = () => {
    const t = h("textarea", { style: "position:fixed;opacity:0" });
    t.value = text;
    document.body.append(t);
    t.select();
    const ok = document.execCommand("copy");
    t.remove();
    if (!ok) throw new Error("copy");
  };
  Promise.resolve().then(() => navigator.clipboard.writeText(text)).catch(old).then(() => toast(msg), () => toast("無法複製，請手動選取：" + text));
}

const alias = (c) => (c.alias ? `（${c.alias.join("、")}）` : "");
const same = (t) => t.toLowerCase().replace(/橙/g, "橘"); // 橙、橘通用，搜尋時當同一字

function colorCard(c, dist) {
  const hex = c.hex.map((x) => x.slice(0, 7));
  return h("li", { class: "color" },
    h("span", { class: "sw", style: swatch(c) }),
    h("div", {}, h("b", {}, c.zh, c.alias && h("span", { class: "aka" }, alias(c))), c.en && h("span", { class: "en", lang: "en" }, c.en),
      dist != null && h("small", {}, `${c.type}・${closeness(dist)}（色差 ${dist.toFixed(1)}）`),
      h("p", { class: "hex" }, hex.map((x) => h("button", { type: "button", title: "複製色碼", "aria-label": `複製色碼 ${x}`, onclick: () => copy(x, `已複製 ${x}`) }, x))),
      h("small", {}, `色號 ${c.code ? c.code + "・" : ""}${c.id}${c.shop ? "・商城新色" : ""}${c.kind === "gradient" ? "・漸變" : c.kind === "multi" ? "・多拼色" : c.clear ? "・透明或半透明" : ""}`)));
}

function colorPage() {
  const box = h("div");
  const count = h("p", { class: "count", role: "status" });
  const hexIn = h("input", { type: "text", class: "hexin", maxlength: 7, spellcheck: "false", "aria-label": "目標色碼", placeholder: "#F47B20", value: colF.target });
  const pick = h("input", { type: "color", "aria-label": "用色盤選目標顏色", value: (parseHex(colF.target) || "#F47B20").toLowerCase() });
  const err = h("small", { class: "err", role: "alert" });
  const setTarget = (v) => { colF.target = v; draw(); };
  hexIn.addEventListener("input", () => {
    const v = parseHex(hexIn.value);
    err.textContent = hexIn.value.trim() && !v ? "色碼要是 #RRGGBB，例如 #F47B20" : "";
    if (v) pick.value = v.toLowerCase();
    setTarget(v || "");
  });
  pick.addEventListener("input", () => { hexIn.value = pick.value.toUpperCase(); err.textContent = ""; setTarget(hexIn.value); });

  function draw() {
    const q = same(colF.q.trim());
    let hit = G.colors.items.filter((c) => (!colF.mat || c.mat === colF.mat) && (!colF.fam || c.fam === colF.fam)
      && (!q || [c.zh, ...(c.alias || []), c.en, c.type, c.code, c.id, ...c.hex.map((x) => x.slice(0, 7))].some((t) => same(t).includes(q))));
    if (colF.target) {
      const goal = lab(rgb(colF.target));
      hit = hit.filter((c) => c.kind === "solid" && !c.clear).map((c) => [c, deltaE(goal, lab(c.rgb))]).sort((a, b) => a[1] - b[1]).slice(0, 12);
      count.textContent = hit.length ? `最接近 ${colF.target} 的 ${hit.length} 種不透明單色` : "這個範圍沒有可比對的單色耗材。";
      box.replaceChildren(h("ul", { class: "colors" }, hit.map(([c, d]) => colorCard(c, d))));
      return;
    }
    count.textContent = hit.length ? `${hit.length} 種顏色` : "找不到符合的顏色。試著放寬篩選條件。";
    const by = Map.groupBy ? Map.groupBy(hit, (c) => c.mat) : hit.reduce((m, c) => m.set(c.mat, [...(m.get(c.mat) || []), c]), new Map());
    box.replaceChildren(...[...MATS.keys()].filter((k) => by.has(k)).map((k) => h("section", { class: "colgroup" },
      h("h2", {}, k, h("small", {}, `${by.get(k).length} 種`)), h("ul", { class: "colors" }, by.get(k).map((c) => colorCard(c))))));
  }

  const matSel = h("select", { "aria-label": "材料", onchange: (e) => { colF.mat = e.target.value; draw(); } },
    h("option", { value: "" }, "全部材料"), [...MATS.values()].filter((m) => m.colors.length).map((m) => h("option", { value: m.name, selected: colF.mat === m.name }, `${m.name}（${m.colors.length}）`)));
  const fams = h("div", { class: "fams", role: "group", "aria-label": "色系" }, ["", ...FAMS].map((f) =>
    h("button", { type: "button", "aria-pressed": colF.fam === f, onclick: (e) => { colF.fam = f; [...fams.children].forEach((b) => b.setAttribute("aria-pressed", b === e.target)); draw(); } }, f || "全部色系")));
  draw();
  return [h("p", { class: "lead" }, `收錄 ${G.colors.items.length} 種官方顏色：Bambu Studio 色碼檔 ${G.colors.items.filter((c) => !c.shop).length} 種（${G.colors.date}），加上中國官方商城 ${G.colors.items.filter((c) => c.shop).length} 種新色（色碼取自商城色塊，尚無英文名）。點色碼即可複製。清單包含舊款，實際有沒有賣以商店為準。中文採台灣與大陸經銷商的常用名，括號內是別名；其他顏色沿用官方中文名。買之前請核對 5 位數色號。`),
    h("div", { class: "find" },
      h("input", { type: "search", "aria-label": "搜尋顏色", placeholder: "輸入中英文名稱、色號或色碼", value: colF.q, oninput: (e) => { colF.q = e.target.value; draw(); } }), matSel),
    fams,
    h("div", { class: "nearest" }, h("b", {}, "找最接近的顏色"), pick, hexIn,
      h("button", { type: "button", class: "btn", onclick: () => { hexIn.value = ""; err.textContent = ""; setTarget(""); } }, "清除"), err),
    count, box,
    h("p", { class: "lead" }, "螢幕色塊只供參考，成品會受光線、層高和表面紋理影響。"),
    h("div", { class: "refs" }, h("h2", {}, "資料來源"), link("c_codes"), ["s_cn", "s_cnp", "s_3b", "s_pr", "s_zf", "s_tk", "s_jb", "s_uc"].map(link))];
}

/* ---------- AMS 槽位規劃 ---------- */
let slotSel = 1;
const isTPU = (n) => /^TPU (?!for AMS)/.test(n);

function slotAdvice() {
  const used = Object.entries(S.slots).map(([n, v]) => ({ n: +n, m: MATS.get(v.mat) }));
  const out = [];
  const add = (lvl, t) => out.push([lvl, t]);
  for (const { n, m } of used) {
    const at = `${n} 號槽的 ${m.name}`;
    if (m.hot && !m.hot.some((v) => v)) { add("stop", `${at}：P3C 不支援這種材料。`); continue; }
    if (isTPU(m.name)) {
      if (n === 2 || n === 6) add("stop", `${at}：要走直通口，但 2、6 號槽沒有直通口。請改放 1、3、5 或 7 號。`);
      else if (n === 4 && used.length > 1) add("care", `${at}：4 號槽的 TPU 建議只印單色，和其他材料一起印時容易脫出。`);
      else add("tip", `${at}：從直通口進料，線材要從料盤下方出線。`);
      if (/2\.85/.test(m.name)) add("care", `${at}：需要另購 2.85 mm 打印頭。`);
    } else if (m.feed && m.feed[0] === 0) add("stop", `${at}：不能走 AMS，要從機背外掛進料。`);
    else if (m.feed && m.feed[0] === 1) add("care", `${at}：從上下料嘴進料失敗風險較高，建議改用機背外掛。`);
    if (!m.feed && !isTPU(m.name)) add("tip", `${at}：官方相容表沒有列出，請先查官方說明。`);
    if (isTPU(m.name) || m.name === "PVA") add("tip", `${at}：很容易吸濕，列印前要充分烘乾。`);
  }
  const names = used.map((u) => u.m.name);
  const low = names.filter((x) => /^PLA/.test(x)), high = names.filter((x) => /^(ABS|ASA|PC|PA\d|PAHT|PPA|PET-CF)/.test(x));
  if (low.length && high.length) add("care", `${low[0]} 和 ${high[0]} 的列印溫度差很多，不建議放在同一次列印。低溫料可能提早軟化而堵頭。`);
  const extra = used.length - 5;
  if (extra > 0) add("care", `你排了 ${used.length} 種料，標配只有 5 個打印頭，要加購 ${extra} 個。`);
  else if (used.some((u) => u.n > 5)) add("tip", "標配的 5 個打印頭裝在 1 到 5 號。要用 6、7 號槽，需要在該位置裝打印頭。");
  const rank = { stop: 0, care: 1, tip: 2 };
  return out.sort((a, b) => rank[a[0]] - rank[b[0]]);
}

function viewSlots() {
  const slotBtn = (n) => {
    const v = S.slots[n], c = v && G.colors.items.find((x) => x.id === v.color);
    return h("button", { type: "button", class: "slot" + (v ? " on" : ""), "aria-pressed": n === slotSel, onclick: () => { slotSel = n; render(); } },
      h("span", { class: "spool", style: c ? swatch(c) : null, "aria-hidden": "true" }), h("b", {}, String(n)),
      h("span", {}, v ? v.mat : "空"), h("small", {}, v ? (c ? c.zh : "未選顏色") : "點選設定"));
  };
  const cur = S.slots[slotSel];
  const mat = cur && MATS.get(cur.mat);
  const change = (v) => { if (v) S.slots[slotSel] = v; else delete S.slots[slotSel]; save(); render(); };
  const used = Object.keys(S.slots).length;
  const advice = slotAdvice();
  const summary = () => Object.entries(S.slots).map(([n, v]) => {
    const c = G.colors.items.find((x) => x.id === v.color);
    return `${n} 號槽　${v.mat}${c ? `　${c.zh}${alias(c)}${c.en && " " + c.en}　${c.hex.map((x) => x.slice(0, 7)).join(" / ")}　色號 ${c.id}` : ""}`;
  }).join("\r\n");
  return [h("div", { class: "page" }, h("h1", {}, "每個槽要放什麼料？"),
    h("p", { class: "lead" }, "先排好再裝料。這裡只是規劃，不會傳到機器。常用的黑、白和支撐料適合放後排，就不用一直換。"),
    h("div", { class: "plan" },
      h("div", {},
        h("div", { class: "slots" }, h("h2", {}, "後排"), h("div", { class: "slotrow" }, [2, 4, 6].map(slotBtn)),
          h("h2", {}, "前排"), h("div", { class: "slotrow" }, [1, 3, 5, 7].map(slotBtn))),
        h("div", { class: "planbtns" },
          h("button", { type: "button", class: "btn", disabled: !used, onclick: () => copy(summary(), "已複製耗材清單") }, "複製清單"),
          h("button", { type: "button", class: "btn", disabled: !used, onclick: () => { if (confirm("要清空所有槽位嗎？")) { S.slots = {}; save(); render(); } } }, "全部清空")),
        h("div", { class: "advice", role: "status" }, !used ? h("p", { class: "none" }, "還沒有放任何材料。") : advice.length
          ? advice.map(([lvl, t]) => h("p", { class: "note " + lvl }, h("b", {}, NOTE[lvl]), h("span", {}, t)))
          : h("p", { class: "allok" }, "這個組合沒有已知問題。"))),
      h("section", { class: "editor" }, h("h2", {}, `${slotSel} 號槽`),
        h("label", {}, "材料", h("select", { onchange: (e) => change(e.target.value ? { mat: e.target.value, color: "" } : null) },
          h("option", { value: "" }, "空"), [...MATS.keys()].map((k) => h("option", { value: k, selected: cur && cur.mat === k }, k)))),
        mat && (mat.colors.length ? h("div", { class: "pick" }, mat.colors.map((c) =>
          h("button", { type: "button", "aria-pressed": c.id === cur.color, onclick: () => change({ mat: cur.mat, color: c.id }) },
            h("span", { class: "sw", style: swatch(c) }), h("span", {}, c.zh, c.alias && h("span", { class: "aka" }, alias(c)), c.en && h("small", { lang: "en" }, c.en)))))
          : h("p", { class: "none" }, "官方色碼檔沒有這種材料的顏色。")))),
    h("div", { class: "refs" }, h("h2", {}, "提醒的依據"), link("w_compat"), link("w_tpu"), link("pdf_p3c"), link("w_faq")))];
}

function viewFix() {
  const LV = { stop: "先停機", care: "可自行處理", ok: "正常或小問題" };
  return [h("div", { class: "page" }, h("h1", {}, "遇到什麼狀況？"),
    h("p", { class: "lead" }, "螢幕有錯誤代碼時，先到「助手」頁掃 QR code，那裡的說明最準。"),
    G.trouble.map((t) => h("details", { class: "fix " + t.lvl },
      h("summary", {}, h("span", {}, t.q), h("small", {}, `${t.tag}・${LV[t.lvl]}`)),
      h("p", {}, t.why), h("ol", { class: "do" }, t.do.map((d) => h("li", {}, d))),
      h("div", { class: "refs" }, t.src.map((id) => link(id))))))];
}

let siteQ = "";
function viewSites() {
  const box = h("div"), count = h("p", { class: "count", role: "status" });
  const draw = () => {
    const q = siteQ.trim().toLowerCase();
    let n = 0;
    box.replaceChildren(...G.sites.groups.map((g) => {
      const hit = g.items.filter((s) => !q || [g.t, s.t, s.n, ...s.links.flat()].some((t) => t.toLowerCase().includes(q)));
      n += hit.length;
      return hit.length ? h("section", { class: "sitegroup" }, h("h2", {}, g.t), g.n && h("p", { class: "lead" }, g.n),
        h("ul", {}, hit.map((s) => h("li", {}, h("h3", {}, s.t), h("p", {}, s.n),
          h("div", {}, s.links.map(([name, u]) => h("a", { href: u, title: u, target: "_blank", rel: "noreferrer", "aria-label": `${s.t} ${name}`, onclick: (e) => openLink(e, u) }, name))))))) : "";
    }));
    count.textContent = n ? `${n} 個網站` : "找不到符合的網站。換個品牌名或用途試試。";
  };
  draw();
  return [h("div", { class: "page" }, h("h1", {}, "3D 列印網站與商城"),
    h("p", { class: "lead" }, `點按鈕會在瀏覽器開啟。連結查核日期：${G.sites.checked}。這裡沒有廣告或分潤，價格與庫存以各網站為準。`),
    h("div", { class: "find" }, h("input", { type: "search", "aria-label": "搜尋網站", placeholder: "輸入品牌、地區或用途，例如：台中、耗材、模型", value: siteQ, oninput: (e) => { siteQ = e.target.value; draw(); } })),
    count, box)];
}

function viewSrc() {
  return [h("div", { class: "page" }, h("h1", {}, "資料來源"),
    h("p", { class: "lead" }, `所有連結會在瀏覽器開啟。內容查核日期：${G.checked}。韌體與說明書更新後，以官方最新版為準。`),
    KINDS.map(([k, name]) => h("section", { class: "srcgroup" }, h("h2", {}, name),
      h("ul", {}, Object.entries(G.sources).filter(([, s]) => s.k === k).map(([id, s]) => h("li", {}, link(id, "src big"), h("p", {}, s.n)))))),
    h("section", { class: "srcgroup" }, h("h2", {}, "關於這個程式"),
      h("p", {}, "這是獨立製作的整理工具，不是 Bambu Lab 的官方產品。文字依上列資料重新整理，顏色名稱由官方簡體中文轉為繁體，步驟圖版權屬於 Bambu Lab，從官方網站連線顯示，沒有收錄在程式裡。"),
      h("p", {}, h("button", { type: "button", class: "btn", onclick: resetAll }, "清除進度，重新開始"))))];
}

function resetAll() {
  if (!confirm("要清除所有步驟的完成紀錄嗎？這個動作無法復原。")) return;
  Object.assign(S, { tab: "setup", setup: 0, op: null, opStep: 0, done: {}, checks: {} }); // 空間尺寸與槽位規劃保留
  save();
  render();
  scrollTo(0, 0);
}

/* ---------- 啟動 ---------- */
function render() {
  current = null;
  $("#tabs").replaceChildren(...TABS.map(([id, t]) =>
    h("button", { type: "button", "aria-current": S.tab === id ? "page" : null, onclick: () => setTab(id) }, t)));
  view.replaceChildren(...{ setup: viewSetup, ops: viewOps, mat: viewMat, slots: viewSlots, fix: viewFix, sites: viewSites, src: viewSrc }[S.tab]());
}

document.addEventListener("keydown", (e) => {
  if (!current || $("#zoom").open || e.altKey || e.ctrlKey || e.metaKey || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
  if (e.key === "ArrowRight") current.next();
  if (e.key === "ArrowLeft" && current.prev) current.prev();
});
$("#zoom").addEventListener("click", (e) => { if (e.target.tagName !== "IMG") $("#zoom").close(); });

Promise.all([api("/api/content"), api("/api/state")]).then(([content, saved]) => {
  G = content;
  initMaterials();
  steps = G.setup.flatMap((ch, ci) => ch.steps.map((step, si) => ({ ch, ci, si, step })));
  for (const k of Object.keys(S)) if (saved[k] != null && typeof saved[k] === (S[k] === null ? "string" : typeof S[k])) S[k] = saved[k];
  if (!TABS.some(([id]) => id === S.tab)) S.tab = "setup";
  if (!steps[S.setup]) S.setup = 0;
  for (const n of Object.keys(S.slots)) if (!MATS.has(S.slots[n].mat)) delete S.slots[n];
  render();
}).catch(() => {
  view.replaceChildren(h("div", { class: "page" }, h("h1", {}, "內容載入失敗"), h("p", {}, "請關閉程式後重新開啟。")));
});
````
