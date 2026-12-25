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
