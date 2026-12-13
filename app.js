/* 到期日總管 — 核心邏輯
 * 解析一句話 → 結構化項目 → 紅黃綠燈排序顯示
 * 資料只存 localStorage。
 */
"use strict";

/* ================= 常數 ================= */
const STORAGE_KEY = "due-date-manager:v1";
const WEEKDAYS = ["日", "一", "二", "三", "四", "五", "六"];

/* ================= 日期工具 ================= */
function startOfDay(d) {
  const x = new Date(d);
  x.setHours(0, 0, 0, 0);
  return x;
}

function today() {
  return startOfDay(new Date());
}

/** 回傳兩者相差的整天數（正數 = 還有幾天） */
function daysBetween(from, to) {
  return Math.round((startOfDay(to) - startOfDay(from)) / 86400000);
}

/** 把 Date 轉成 YYYY-MM-DD（本地時區） */
function isoDate(d) {
  const x = startOfDay(d);
  const m = String(x.getMonth() + 1).padStart(2, "0");
  const day = String(x.getDate()).padStart(2, "0");
  return `${x.getFullYear()}-${m}-${day}`;
}

function parseISO(s) {
  const [y, m, d] = s.split("-").map(Number);
  return new Date(y, m - 1, d);
}

function friendlyDate(d) {
  return `${d.getMonth() + 1}/${d.getDate()}（${WEEKDAYS[d.getDay()]}）`;
}

/* ================= 解析 =================
 * 支援的寫法（空白分隔，順序自由）：
 *   房租 每月5號 8500
 *   卡費 12/20 3200
 *   圖書館還書 3天後
 *   實習申請截止 12/18
 *   咖啡還錢 明天
 */
function parseInput(raw) {
  const text = raw.trim();
  if (!text) return { error: "先輸入一句話，例如：房租 每月5號 8500" };

  // 「每月 5號」（中間有空格）先併成同一個 token
  const normalized = text.replace(/(每[個个]?月)\s+(\d{1,2}[號号日])/, "$1$2");
  const tokens = normalized.split(/\s+/);
  const used = new Set();
  let due = null;        // {kind:'once', date} | {kind:'monthly', day} | {kind:'weekly', weekday}
  let amount = null;
  const titleParts = [];

  const mark = (i) => used.add(i);

  for (let i = 0; i < tokens.length; i++) {
    const t = tokens[i];
    let m;

    // 每月 N 號（每月5號 / 每月 5 號 / 每月5日）
    if ((m = t.match(/^每[個个]?月(\d{1,2})[號号日]?$/))) {
      const day = Number(m[1]);
      if (day >= 1 && day <= 31) { due = { kind: "monthly", day }; mark(i); continue; }
    }
    // 每週 X（每週一 / 每週五）
    if ((m = t.match(/^每[週周]([一二三四五六日天])$/))) {
      const idx = WEEKDAYS.indexOf(m[1] === "天" ? "日" : m[1]);
      if (idx >= 0) { due = { kind: "weekly", weekday: idx }; mark(i); continue; }
    }
    // N天後 / N 週後
    if ((m = t.match(/^(\d{1,3})\s*天後$/))) {
      const d = today(); d.setDate(d.getDate() + Number(m[1]));
      due = { kind: "once", date: isoDate(d) }; mark(i); continue;
    }
    if ((m = t.match(/^(\d{1,2})\s*[週周後]?$/)) && tokens[i + 1] === "後") {
      const d = today(); d.setDate(d.getDate() + Number(m[1]) * 7);
      due = { kind: "once", date: isoDate(d) }; mark(i); mark(i + 1); i++; continue;
    }
    // 今天 / 明天 / 後天 / 大後天
    if (/^(今天|今日)$/.test(t)) { due = { kind: "once", date: isoDate(today()) }; mark(i); continue; }
    if (/^(明天|明日)$/.test(t)) { const d = today(); d.setDate(d.getDate() + 1); due = { kind: "once", date: isoDate(d) }; mark(i); continue; }
    if (/^(後天)$/.test(t)) { const d = today(); d.setDate(d.getDate() + 2); due = { kind: "once", date: isoDate(d) }; mark(i); continue; }
    if (/^(大後天)$/.test(t)) { const d = today(); d.setDate(d.getDate() + 3); due = { kind: "once", date: isoDate(d) }; mark(i); continue; }
    // M/D 或 M-D（含年份 YYYY-MM-DD）
    if ((m = t.match(/^(\d{4})-(\d{1,2})-(\d{1,2})$/))) {
      due = { kind: "once", date: `${m[1]}-${String(m[2]).padStart(2, "0")}-${String(m[3]).padStart(2, "0")}` };
      mark(i); continue;
    }
    if ((m = t.match(/^(\d{1,2})[\/\-](\d{1,2})$/))) {
      const mo = Number(m[1]), da = Number(m[2]);
      if (mo >= 1 && mo <= 12 && da >= 1 && da <= 31) {
        let year = today().getFullYear();
        const candidate = new Date(year, mo - 1, da);
        if (daysBetween(today(), candidate) < -180) year += 1; // 已過半年 → 視為明年
        due = { kind: "once", date: isoDate(new Date(year, mo - 1, da)) };
        mark(i); continue;
      }
    }
    // 金額：8500 / 8500元 / $8500 / 3,200元
    if ((m = t.match(/^\$?\s*(\d{1,3}(?:,\d{3})+|\d{2,})(?:元)?$/))) {
      // 2 位數以上單一數字視為金額（1~99 的純數字太容易與日期混淆，要求 ≥100）
      const val = Number(m[1].replace(/,/g, ""));
      if (val >= 100) { amount = val; mark(i); continue; }
    }
  }

  for (let i = 0; i < tokens.length; i++) if (!used.has(i)) titleParts.push(tokens[i]);
  const title = titleParts.join(" ");

  if (!due) return { error: "沒看懂日期。試試：12/20、3天後、明天、每月5號" };
  if (!title) return { error: "沒看懂名稱。試試：房租 每月5號 8500" };

  return { item: { id: uid(), title, due, amount } };
}

function uid() {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
}

/* ================= 到期日計算 =================
 * 回傳「下一次到期日」的 Date（可能是過去 → 已逾期）
 */
function nextDue(item) {
  const t = today();
  if (item.due.kind === "once") return parseISO(item.due.date);

  if (item.due.kind === "monthly") {
    let d = new Date(t.getFullYear(), t.getMonth(), item.due.day);
    if (daysBetween(t, d) < 0) d = new Date(t.getFullYear(), t.getMonth() + 1, item.due.day);
    return startOfDay(d);
  }

  if (item.due.kind === "weekly") {
    let diff = (item.due.weekday - t.getDay() + 7) % 7;
    const d = new Date(t); d.setDate(t.getDate() + diff);
    return startOfDay(d);
  }
  return t;
}

/** 狀態燈號：overdue / soon / week / ok */
function statusOf(item) {
  const diff = daysBetween(today(), nextDue(item));
  if (diff < 0) return { key: "overdue", diff, label: `逾期 ${-diff} 天` };
  if (diff === 0) return { key: "soon", diff, label: "就是今天" };
  if (diff <= 3) return { key: "soon", diff, label: `還有 ${diff} 天` };
  if (diff <= 7) return { key: "week", diff, label: `還有 ${diff} 天` };
  return { key: "ok", diff, label: `還有 ${diff} 天` };
}

function dueDescription(item) {
  if (item.due.kind === "once") {
    const d = parseISO(item.due.date);
    return `${friendlyDate(d)} 截止`;
  }
  if (item.due.kind === "monthly") return `每月 ${item.due.day} 號`;
  return `每週${WEEKDAYS[item.due.weekday]}`;
}

/* ================= 資料儲存 ================= */
let items = [];

function load() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    items = raw ? JSON.parse(raw) : [];
    if (!Array.isArray(items)) items = [];
  } catch { items = []; }
}

function save() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
}

/* ================= 範例資料 ================= */
function sampleItems() {
  const t = today();
  const plus = (n) => { const d = new Date(t); d.setDate(t.getDate() + n); return isoDate(d); };
  return [
    { id: uid(), title: "房租", due: { kind: "monthly", day: 5 }, amount: 8500 },
    { id: uid(), title: "信用卡費", due: { kind: "once", date: plus(2) }, amount: 3200 },
    { id: uid(), title: "學分費繳費期限", due: { kind: "once", date: plus(5) }, amount: 12000 },
    { id: uid(), title: "圖書館還書", due: { kind: "once", date: plus(1) }, amount: null },
    { id: uid(), title: "實習申請截止", due: { kind: "once", date: plus(-2) }, amount: null },
    { id: uid(), title: "網路費", due: { kind: "monthly", day: 20 }, amount: 699 },
    { id: uid(), title: "健身房會費", due: { kind: "weekly", weekday: 1 }, amount: 300 },
  ];
}

/* ================= 渲染 ================= */
let currentFilter = "all";

function render() {
  const t = today();

  document.getElementById("todayDate").textContent =
    `${t.getFullYear()}/${t.getMonth() + 1}/${t.getDate()}（${WEEKDAYS[t.getDay()]}）`;

  const sorted = items.slice().sort((a, b) => nextDue(a) - nextDue(b));

  // 統計
  let overdue = 0, soon = 0, week = 0, monthMoney = 0;
  const monthEnd = new Date(t.getFullYear(), t.getMonth() + 1, 0);
  for (const it of sorted) {
    const st = statusOf(it);
    if (st.key === "overdue") overdue++;
    else if (st.key === "soon") soon++;
    else if (st.key === "week") week++;
    const nd = nextDue(it);
    if (it.amount && nd >= t && nd <= monthEnd) monthMoney += it.amount;
  }
  document.getElementById("statOverdue").textContent = overdue;
  document.getElementById("statSoon").textContent = soon;
  document.getElementById("statWeek").textContent = week;
  document.getElementById("statMoney").textContent = "$" + monthMoney.toLocaleString();

  // 警報區：逾期 + 3 天內
  const urgent = sorted.filter((it) => ["overdue", "soon"].includes(statusOf(it).key));
  const alertZone = document.getElementById("alertZone");
  const alertList = document.getElementById("alertList");
  alertZone.hidden = urgent.length === 0;
  alertList.innerHTML = "";
  for (const it of urgent) alertList.appendChild(row(it, true));

  // 主清單（依篩選）
  const list = document.getElementById("itemList");
  const filtered = sorted.filter((it) => {
    if (currentFilter === "month") {
      const nd = nextDue(it);
      return nd.getMonth() === t.getMonth() && nd.getFullYear() === t.getFullYear();
    }
    if (currentFilter === "recurring") return it.due.kind !== "once";
    return true;
  });

  list.innerHTML = "";
  for (const it of filtered) list.appendChild(row(it, false));

  document.getElementById("emptyState").hidden = items.length > 0;
}

function row(it, compact) {
  const st = statusOf(it);
  const li = document.createElement("li");
  li.className = "item";

  const recurBadge = it.due.kind !== "once"
    ? '<span class="badge-recur">重複</span>' : "";

  li.innerHTML = `
    <span class="light ${st.key}" title="${st.label}"></span>
    <div class="item-main">
      <div class="item-title">${escapeHtml(it.title)}${recurBadge}</div>
      <div class="item-sub">${dueDescription(it)}${it.amount ? "" : ""}</div>
    </div>
    <div class="item-right">
      <span class="days ${st.key}">${st.label}</span>
      ${it.amount ? `<span class="amount">$${it.amount.toLocaleString()}</span>` : ""}
    </div>
    <button class="item-del" aria-label="刪除" title="刪除">✕</button>
  `;
  li.querySelector(".item-del").addEventListener("click", () => {
    items = items.filter((x) => x.id !== it.id);
    save(); render();
  });
  return li;
}

function escapeHtml(s) {
  return s.replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

/* ================= 提示 ================= */
function showHint(text, isError) {
  const el = document.getElementById("parseHint");
  el.hidden = false;
  el.textContent = text;
  el.classList.toggle("error", !!isError);
}

/* ================= 事件 ================= */
function bind() {
  document.getElementById("addForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const input = document.getElementById("addInput");
    const res = parseInput(input.value);
    if (res.error) { showHint(res.error, true); return; }
    items.push(res.item);
    save();
    input.value = "";
    showHint(`✅ 已加入「${res.item.title}」— ${dueDescription(res.item)}`, false);
    render();
  });

  document.querySelectorAll(".chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = document.getElementById("addInput");
      input.value = btn.dataset.fill;
      input.focus();
    });
  });

  document.getElementById("filters").addEventListener("click", (e) => {
    const btn = e.target.closest(".filter");
    if (!btn) return;
    currentFilter = btn.dataset.filter;
    document.querySelectorAll(".filter").forEach((b) => b.classList.toggle("active", b === btn));
    render();
  });

  document.getElementById("btnSample").addEventListener("click", () => {
    items = sampleItems();
    save(); render();
    showHint("已載入範例資料（可隨時清空）", false);
  });

  document.getElementById("btnClear").addEventListener("click", () => {
    if (items.length && confirm("確定清空所有項目？")) {
      items = []; save(); render();
    }
  });

  document.getElementById("btnExport").addEventListener("click", () => {
    const blob = new Blob([JSON.stringify(items, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `到期日總管-${isoDate(today())}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  });

  document.getElementById("btnImport").addEventListener("click", () =>
    document.getElementById("importFile").click());

  document.getElementById("importFile").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const data = JSON.parse(reader.result);
        if (!Array.isArray(data)) throw new Error();
        items = data; save(); render();
        showHint(`已匯入 ${data.length} 筆項目`, false);
      } catch {
        showHint("匯入失敗：檔案格式不正確", true);
      }
    };
    reader.readAsText(file);
    e.target.value = "";
  });
}

/* ================= 啟動 ================= */
load();
bind();
render();
