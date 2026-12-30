#!/usr/bin/env python3
"""Scan .ai-tasks/<slug>/ folders, emit board_data.js (with 01-04 docs), and auto-create board.html."""
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOC_FILES = ("01_context.md", "02_plan.md", "03_review.md", "04_delivery.md")
MAX_DOC_CHARS = 40000

BOARD_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>双 Agent 便签看板 · 单基线工作台</title>
<style>
  :root {
    --bg: #f4f1ea;
    --panel: #ebe6dc;
    --ink: #24221f;
    --muted: #6c665d;
    --accent: #2c5f8a;
    --yellow: #fff3a8;
    --blue: #d7ecff;
    --green: #d8f5d6;
    --pink: #ffdce5;
    --shadow: 0 6px 16px rgba(36, 34, 31, 0.10);
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    background: radial-gradient(circle at 20% 0%, #faf8f3 0%, var(--bg) 70%);
    color: var(--ink);
    min-height: 100vh;
  }
  header {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px 14px;
    padding: 14px 22px;
    background: #fffdf8;
    border-bottom: 1px solid #e1dad0;
    position: sticky;
    top: 0;
    z-index: 20;
  }
  .brand h1 { margin: 0; font-size: 18px; letter-spacing: 0.2px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .brand p { margin: 2px 0 0; font-size: 12px; color: var(--muted); }
  .sync-badge {
    font-size: 11px; font-weight: 500; padding: 2px 8px; border-radius: 999px;
    background: #eef4f8; color: var(--accent); border: 1px solid #cfe0ee;
  }
  .toolbar { display: flex; gap: 7px; flex-wrap: wrap; align-items: center; }
  .search-box {
    border: 1px solid #d5cdc0; background: #faf8f3; color: var(--ink);
    padding: 6px 10px; border-radius: 8px; font-size: 13px; width: 190px;
  }
  .search-box:focus { outline: 2px solid #b8d3ea; background: #fff; }
  .color-filters { display: flex; gap: 4px; align-items: center; background: #f5f1e8; padding: 4px 6px; border-radius: 8px; border: 1px solid #e1dad0; }
  .cdot {
    width: 16px; height: 16px; border-radius: 50%; border: 2px solid rgba(0,0,0,0.16);
    cursor: pointer; padding: 0; transition: transform 0.12s;
  }
  .cdot:hover { transform: scale(1.15); }
  .cdot.active { border-color: var(--ink); box-shadow: 0 0 0 2px #fff inset; }
  .cdot.all { background: conic-gradient(var(--pink) 0 90deg, var(--yellow) 90deg 180deg, var(--blue) 180deg 270deg, var(--green) 270deg); }
  .cdot.pink { background: var(--pink); }
  .cdot.yellow { background: var(--yellow); }
  .cdot.blue { background: var(--blue); }
  .cdot.green { background: var(--green); }
  .proj-bar {
    display: none; gap: 6px; flex-wrap: wrap; padding: 10px 24px 0; align-items: center;
  }
  .proj-bar.show { display: flex; }
  .proj-pill {
    font-size: 12px; padding: 4px 10px; border-radius: 999px;
    border: 1px solid #d5cdc0; background: #fffdf8; color: var(--ink); cursor: pointer;
  }
  .proj-pill.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  button {
    border: 1px solid #d5cdc0;
    background: #fff;
    color: var(--ink);
    padding: 6px 11px;
    border-radius: 8px;
    font-size: 12.5px;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  button:hover { background: #f5f1e8; transform: translateY(-1px); }
  button.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  button.primary:hover { background: #224b6e; }
  button.toggle-on { background: #e6f4ea; border-color: #8cc99b; color: #1d5a2e; }
  main {
    display: grid;
    grid-template-columns: repeat(4, minmax(265px, 1fr));
    gap: 16px;
    padding: 16px 22px 36px;
    overflow-x: auto;
  }
  .col {
    background: var(--panel);
    border-radius: 14px;
    padding: 12px;
    min-height: 72vh;
    display: flex;
    flex-direction: column;
    gap: 11px;
    border: 1px solid #dfd8cc;
  }
  .col.drag-over { outline: 2px dashed var(--accent); background: #e3ecf4; }
  .col-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 4px 6px;
    font-weight: 700;
    font-size: 14px;
  }
  .count {
    font-size: 12px;
    background: rgba(0,0,0,0.08);
    padding: 2px 8px;
    border-radius: 999px;
  }
  .note {
    border-radius: 10px;
    padding: 12px 13px;
    box-shadow: var(--shadow);
    cursor: grab;
    position: relative;
    transition: transform 0.12s ease, box-shadow 0.12s ease;
    border: 1px solid rgba(0,0,0,0.06);
  }
  .note:hover { transform: translateY(-2px); box-shadow: 0 10px 22px rgba(36, 34, 31, 0.14); }
  .note.flash { animation: pulse 1.2s ease; }
  @keyframes pulse { 0% { box-shadow: 0 0 0 4px rgba(44,95,138,0.45); } 100% { box-shadow: var(--shadow); } }
  .note.yellow { background: var(--yellow); }
  .note.blue { background: var(--blue); }
  .note.green { background: var(--green); }
  .note.pink { background: var(--pink); }
  .note-title {
    font-weight: 700; font-size: 14px; margin: 0 0 6px; line-height: 1.35; cursor: pointer;
  }
  .note-title:hover { text-decoration: underline; text-underline-offset: 2px; }
  .note-desc {
    font-size: 12.5px; color: #3d3933; margin: 0 0 9px; line-height: 1.48;
    display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;
    white-space: pre-wrap; word-break: break-word;
  }
  .meta { display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 7px; }
  .tag {
    font-size: 11px;
    padding: 2px 7px;
    border-radius: 6px;
    background: rgba(255,255,255,0.72);
    border: 1px solid rgba(0,0,0,0.08);
  }
  .tag.branch { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }
  .tag.proj { background: #24221f; color: #fffdf8; border-color: #24221f; }
  .stages { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin-bottom: 8px; }
  .stage-pill {
    font-size: 10.5px; text-align: center; padding: 3px 2px; border-radius: 6px;
    background: rgba(255,255,255,0.45); color: #7a7369; border: 1px dashed rgba(0,0,0,0.12);
    cursor: default; user-select: none;
  }
  .stage-pill.done {
    background: rgba(255,255,255,0.88); color: #1d5a2e; border: 1px solid rgba(29,90,46,0.28);
    font-weight: 600; cursor: pointer;
  }
  .stage-pill.done:hover { background: #fff; border-color: var(--accent); color: var(--accent); }
  .note-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    border-top: 1px dashed rgba(0,0,0,0.12);
    padding-top: 7px;
    font-size: 11px;
  }
  .note-actions button { padding: 3px 7px; font-size: 11px; border-radius: 6px; }
  .note-actions button.approve { background: #e6f4ea; border-color: #8cc99b; color: #1d5a2e; font-weight: 600; }
  .fold-btn {
    width: 100%; border-style: dashed; background: rgba(255,255,255,0.55); color: var(--muted);
    font-size: 12px; padding: 7px;
  }
  .empty { text-align: center; color: var(--muted); font-size: 12px; padding: 24px 8px; border: 1px dashed #cfc7ba; border-radius: 10px; }

  /* Right Detail Drawer (Warm Paper Style) */
  .drawer-mask {
    position: fixed; inset: 0; background: rgba(20, 18, 15, 0.35); z-index: 40;
    opacity: 0; pointer-events: none; transition: opacity 0.18s ease;
  }
  .drawer-mask.open { opacity: 1; pointer-events: auto; }
  .drawer {
    position: fixed; top: 0; right: 0; height: 100vh; width: min(680px, 94vw);
    background: #fffdf8; border-left: 1px solid #dfd8cc; box-shadow: -12px 0 36px rgba(36,34,31,0.18);
    z-index: 50; transform: translateX(100%); transition: transform 0.2s ease;
    display: flex; flex-direction: column;
  }
  .drawer.open { transform: translateX(0); }
  .drawer-head {
    padding: 16px 20px 12px; border-bottom: 1px solid #e6dfd4; background: #faf7f0;
    display: flex; justify-content: space-between; align-items: flex-start; gap: 12px;
  }
  .drawer-head h2 { margin: 0 0 6px; font-size: 17px; }
  .drawer-tabs {
    display: flex; gap: 6px; padding: 10px 20px; border-bottom: 1px solid #e6dfd4; background: #fffdf8; flex-wrap: wrap;
  }
  .dtab {
    font-size: 12.5px; padding: 5px 11px; border-radius: 8px; border: 1px solid #d5cdc0; background: #f6f3ec; color: var(--muted);
  }
  .dtab.has { color: var(--ink); background: #fff; }
  .dtab.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .drawer-body {
    flex: 1; overflow-y: auto; padding: 16px 22px 28px; font-size: 13.5px; line-height: 1.65; color: #2b2824;
  }
  .drawer-body h1, .drawer-body h2, .drawer-body h3 { margin: 14px 0 6px; color: var(--ink); }
  .drawer-body h1 { font-size: 17px; border-bottom: 1px solid #ebe5da; padding-bottom: 4px; }
  .drawer-body h2 { font-size: 15px; }
  .drawer-body h3 { font-size: 14px; }
  .drawer-body pre {
    background: #24221f; color: #f6f3ec; padding: 10px 12px; border-radius: 8px;
    overflow-x: auto; font: 12px/1.5 ui-monospace, Consolas, monospace;
  }
  .drawer-body code {
    background: #efeae0; padding: 1px 5px; border-radius: 4px; font: 12px ui-monospace, Consolas, monospace;
  }
  .drawer-body pre code { background: none; padding: 0; }
  .drawer-body blockquote { margin: 8px 0; padding: 6px 12px; border-left: 3px solid var(--accent); background: #f4f1ea; color: #4b463e; border-radius: 0 6px 6px 0; }
  .drawer-body ul { padding-left: 20px; margin: 6px 0; }
  .drawer-foot {
    padding: 12px 20px; border-top: 1px solid #e6dfd4; background: #faf7f0;
    display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;
  }

  dialog {
    border: none; border-radius: 14px; padding: 20px; width: min(480px, 92vw);
    box-shadow: 0 20px 50px rgba(0,0,0,0.22); background: #fffdf8;
  }
  dialog::backdrop { background: rgba(20, 18, 15, 0.45); }
  .field { margin-bottom: 11px; }
  .field label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 4px; }
  .field input, .field textarea, .field select {
    width: 100%; padding: 8px 10px; border: 1px solid #d5cdc0; border-radius: 8px; font-size: 13px; font-family: inherit;
  }
  .row2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .dlg-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 14px; }
  .toast {
    position: fixed; bottom: 18px; right: 20px; background: #24221f; color: #fff;
    padding: 8px 14px; border-radius: 8px; font-size: 12.5px; opacity: 0; pointer-events: none;
    transition: opacity 0.2s ease; z-index: 80;
  }
  .toast.show { opacity: 1; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1><span id="boardTitle">📌 双 Agent 便签看板</span><span class="sync-badge" id="syncBadge">等待数据</span></h1>
    <p>铁律：1 张便签 = 1 条基线分支 = 1 个写手 + 1 个只读审查者（点便签可原地看 01~04 文档 · 快捷键：/ 搜索 · N 新建 · Esc 关闭）</p>
  </div>
  <div class="toolbar">
    <input id="searchInput" class="search-box" type="search" placeholder="筛选标题 / 分支 / 摘要..." />
    <div class="color-filters" title="按便签颜色筛选">
      <button class="cdot all active" data-c="all" title="全部颜色"></button>
      <button class="cdot pink" data-c="pink" title="阻塞 / 待拍板"></button>
      <button class="cdot yellow" data-c="yellow" title="常规推进"></button>
      <button class="cdot blue" data-c="blue" title="调研 / 方案"></button>
      <button class="cdot green" data-c="green" title="已验证 / 已归档"></button>
    </div>
    <button id="autoBtn" class="toggle-on" onclick="toggleAutoSync()">🔄 自动同步 5s</button>
    <button class="primary" onclick="openModal()">+ 新建便签</button>
    <button onclick="exportJSON()">导出</button>
    <button onclick="document.getElementById('importFile').click()">导入</button>
    <input id="importFile" type="file" accept=".json" style="display:none" onchange="importJSON(event)" />
  </div>
</header>

<div id="projBar" class="proj-bar"></div>
<main id="board"></main>

<!-- Slide-out Detail Drawer -->
<div id="drawerMask" class="drawer-mask" onclick="closeDrawer()"></div>
<aside id="drawer" class="drawer" aria-hidden="true">
  <div class="drawer-head">
    <div>
      <h2 id="dTitle">任务详情</h2>
      <div class="meta" id="dMeta"></div>
    </div>
    <button onclick="closeDrawer()">✕ 关闭</button>
  </div>
  <div class="drawer-tabs" id="dTabs"></div>
  <div class="drawer-body" id="dBody"></div>
  <div class="drawer-foot">
    <span id="dPath" style="font-family:monospace;font-size:12px;color:#6c665d;"></span>
    <div style="display:flex;gap:6px;">
      <button id="dCopyRelay">复制接棒指令</button>
      <button id="dCopyApprove" class="primary">复制放行/归档指令</button>
    </div>
  </div>
</aside>

<dialog id="noteModal">
  <form method="dialog" onsubmit="saveNote(event)">
    <h3 id="modalTitle" style="margin:0 0 12px;">新建便签</h3>
    <input type="hidden" id="fId" />
    <div class="field">
      <label>任务标题（一句话 P0 目标）</label>
      <input id="fTitle" required placeholder="例如：修复走廊重定位跳变 / 离线盲测验收" />
    </div>
    <div class="row2">
      <div class="field">
        <label>任务目录（.ai-tasks/&lt;slug&gt;）</label>
        <input id="fSlug" placeholder="20261230-task-slug" />
      </div>
      <div class="field">
        <label>基线仓库与分支</label>
        <input id="fBranch" placeholder="repo@feat/branch-name" />
      </div>
    </div>
    <div class="row2">
      <div class="field">
        <label>唯一写手 → 只读审查者</label>
        <select id="fRoles">
          <option value="Antigravity → Codex(只读)">Antigravity 写 → Codex 审</option>
          <option value="Codex → Antigravity(只读)">Codex 写 → Antigravity 审</option>
          <option value="主笔 → 只读审查">主笔 → 只读审查</option>
        </select>
      </div>
      <div class="field">
        <label>便签颜色 / 优先级</label>
        <select id="fColor">
          <option value="yellow">🟡 常规（黄）</option>
          <option value="pink">🔴 阻塞 / 等拍板（粉）</option>
          <option value="blue">🔵 调研 / 方案中（蓝）</option>
          <option value="green">🟢 已验证 / 可上线（绿）</option>
        </select>
      </div>
    </div>
    <div class="field">
      <label>当前状态列</label>
      <select id="fCol">
        <option value="todo">📝 待办便签</option>
        <option value="discuss">💬 方案与推进（≤2轮）</option>
        <option value="review">👀 待我复核 / 验收</option>
        <option value="done">✅ 已归档</option>
      </select>
    </div>
    <div class="field">
      <label>核心备注 / 明确不做项 / 验收标准</label>
      <textarea id="fDesc" rows="3" placeholder="不改什么、当前卡点、验证方式..."></textarea>
    </div>
    <div class="dlg-actions">
      <button type="button" onclick="document.getElementById('noteModal').close()">取消</button>
      <button type="submit" class="primary">保存便签</button>
    </div>
  </form>
</dialog>

<div id="toast" class="toast"></div>

<script src="./board_data.js"></script>
<script>
const COLS = [
  { id: 'todo',    title: '📝 待办便签' },
  { id: 'discuss', title: '💬 方案与推进（≤2轮）' },
  { id: 'review',  title: '👀 待我复核 / 验收' },
  { id: 'done',    title: '✅ 已归档' }
];
const STAGES = [
  { file: '01_context.md',  short: '现场', label: '01 现场上下文' },
  { file: '02_plan.md',     short: '方案', label: '02 方案计划' },
  { file: '03_review.md',   short: '互审', label: '03 交叉互审' },
  { file: '04_delivery.md', short: '交付', label: '04 交付记录' },
];
const STORAGE_KEY = 'dual_agent_sticky_board_v2::' + location.pathname;
const COL_OVERRIDE_KEY = 'dual_agent_sticky_cols_v2::' + location.pathname;
const DONE_VISIBLE_DEFAULT = 3;

let filterColor = 'all';
let filterProject = 'all';
let showAllDone = false;
let autoSyncOn = true;
let lastSyncStamp = '';
let knownSignatures = {};
let notes = [];
let activeDrawerId = null;
let activeDrawerTab = null;

function normCol(c) {
  const v = String(c || 'todo').toLowerCase();
  if (['done', 'delivered', 'closed'].includes(v)) return 'done';
  if (['review', 'audit', 'verify'].includes(v)) return 'review';
  if (['discuss', 'plan', 'doing', 'in_progress', 'implement'].includes(v)) return 'discuss';
  return 'todo';
}
function normColor(c) {
  return ['yellow', 'blue', 'green', 'pink'].includes(c) ? c : (c === 'red' ? 'pink' : 'yellow');
}
function normRoles(r) {
  if (!r) return '主笔 → 只读审查';
  return Array.isArray(r) ? r.join(' → ') : String(r);
}
function escapeHtml(s) {
  return String(s || '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function escapeAttr(s) { return String(s || '').replace(/\\/g, '\\\\').replace(/'/g, "\\'"); }

function loadState() {
  let colOverrides = {};
  let localNotes = [];
  try { colOverrides = JSON.parse(localStorage.getItem(COL_OVERRIDE_KEY) || '{}') || {}; } catch {}
  try { localNotes = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]') || []; } catch {}

  const rawAuto = Array.isArray(window.BOARD_AUTO_NOTES)
    ? window.BOARD_AUTO_NOTES
    : (Array.isArray(window.BOARD_DATA) ? window.BOARD_DATA : []);

  const autoNotes = rawAuto.map(n => {
    const slug = n.slug || String(n.id || '').replace(/^auto:/, '');
    const project = n.project || window.BOARD_PROJECT || '';
    const id = n.id || ('auto:' + (project ? project + ':' : '') + slug);
    const files = Array.isArray(n.files) ? n.files : Object.keys(n.docs || {});
    return {
      id, auto: true, slug, project,
      title: n.title || slug,
      col: colOverrides[id] ? normCol(colOverrides[id]) : normCol(n.col),
      color: normColor(n.color),
      branch: n.branch || '',
      roles: normRoles(n.roles),
      desc: n.desc || n.summary || '',
      files,
      docs: n.docs || {},
      updated_at: n.updated_at || ''
    };
  });

  const autoKeys = new Set(autoNotes.map(n => n.project + '::' + n.slug));
  notes = [...autoNotes, ...localNotes.filter(n => !n.auto && !autoKeys.has((n.project || '') + '::' + n.slug))];
  window._colOverrides = colOverrides;

  if (window.BOARD_PROJECT) {
    document.title = `双 Agent 便签看板 · ${window.BOARD_PROJECT}`;
    document.getElementById('boardTitle').textContent = `📌 双 Agent 便签看板 · ${window.BOARD_PROJECT}`;
  }
  document.getElementById('syncBadge').textContent =
    window.BOARD_SYNCED_AT ? `已同步 ${window.BOARD_SYNCED_AT.slice(5)}` : '已加载';
}

function persist() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(notes.filter(n => !n.auto)));
  localStorage.setItem(COL_OVERRIDE_KEY, JSON.stringify(window._colOverrides || {}));
}

function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 2200);
}

function renderProjectBar() {
  const bar = document.getElementById('projBar');
  const projects = [...new Set(notes.map(n => n.project).filter(Boolean))];
  if (projects.length <= 1) { bar.classList.remove('show'); return; }
  bar.classList.add('show');
  bar.innerHTML = `<span style="font-size:12px;color:#6c665d;">项目筛选：</span>` +
    ['all', ...projects].map(p => {
      const cnt = p === 'all' ? notes.length : notes.filter(n => n.project === p).length;
      const active = filterProject === p ? 'active' : '';
      return `<button class="proj-pill ${active}" onclick="setProject('${escapeAttr(p)}')">${p === 'all' ? '全部项目' : escapeHtml(p)} (${cnt})</button>`;
    }).join('');
}

function setProject(p) { filterProject = p; render(); }

function render(changedIds = new Set()) {
  renderProjectBar();
  const kw = document.getElementById('searchInput').value.trim().toLowerCase();
  const multiProj = new Set(notes.map(n => n.project).filter(Boolean)).size > 1;
  const visible = notes.filter(n => {
    if (filterProject !== 'all' && n.project !== filterProject) return false;
    if (filterColor !== 'all' && normColor(n.color) !== filterColor) return false;
    if (kw && !(n.title + ' ' + n.branch + ' ' + n.desc + ' ' + n.slug + ' ' + n.project).toLowerCase().includes(kw)) return false;
    return true;
  });

  const board = document.getElementById('board');
  board.innerHTML = '';
  for (const col of COLS) {
    const colEl = document.createElement('section');
    colEl.className = 'col';
    colEl.dataset.col = col.id;
    colEl.ondragover = e => { e.preventDefault(); colEl.classList.add('drag-over'); };
    colEl.ondragleave = () => colEl.classList.remove('drag-over');
    colEl.ondrop = e => {
      e.preventDefault();
      colEl.classList.remove('drag-over');
      const id = e.dataTransfer.getData('text/plain');
      const n = notes.find(x => x.id === id);
      if (n) {
        n.col = col.id;
        if (n.auto) (window._colOverrides = window._colOverrides || {})[n.id] = col.id;
        persist();
        render();
      }
    };

    const items = visible.filter(n => n.col === col.id);
    colEl.innerHTML = `<div class="col-head"><span>${col.title}</span><span class="count">${items.length}</span></div>`;

    if (!items.length) {
      colEl.innerHTML += `<div class="empty">暂无便签</div>`;
    } else {
      const limit = (col.id === 'done' && !showAllDone && !kw) ? DONE_VISIBLE_DEFAULT : items.length;
      for (const n of items.slice(0, limit)) {
        const card = document.createElement('article');
        card.className = `note ${normColor(n.color)}${changedIds.has(n.id) ? ' flash' : ''}`;
        card.draggable = true;
        card.ondragstart = e => e.dataTransfer.setData('text/plain', n.id);

        const stageHtml = STAGES.map(st => {
          const has = (n.files && n.files.includes(st.file)) || (n.docs && n.docs[st.file]);
          const cls = has ? 'stage-pill done' : 'stage-pill';
          const click = has ? `onclick="openDrawer('${escapeAttr(n.id)}','${st.file}')"` : '';
          return `<span class="${cls}" ${click} title="${st.label}">${has ? '✓' : '○'} ${st.short}</span>`;
        }).join('');

        const taskPath = `.ai-tasks/${n.slug || n.id}/`;
        const approveBtn = col.id === 'review'
          ? `<button class="approve" onclick="copyApprove('${escapeAttr(n.id)}')" title="复制验收放行指令">放行</button>` : '';
        card.innerHTML = `
          <div class="note-title" onclick="openDrawer('${escapeAttr(n.id)}')">${n.auto ? '⚡ ' : ''}${escapeHtml(n.title)}</div>
          <div class="meta">
            ${multiProj && n.project ? `<span class="tag proj">${escapeHtml(n.project)}</span>` : ''}
            ${n.branch ? `<span class="tag branch">${escapeHtml(n.branch)}</span>` : ''}
            <span class="tag">${escapeHtml(n.roles)}</span>
            ${n.updated_at ? `<span class="tag">${escapeHtml(n.updated_at.replace('T',' ').slice(5,16))}</span>` : ''}
          </div>
          ${n.desc ? `<div class="note-desc" title="${escapeAttr(n.desc)}">${escapeHtml(n.desc)}</div>` : ''}
          <div class="stages">${stageHtml}</div>
          <div class="note-actions">
            <span style="color:#5b554c;font-family:monospace;">${escapeHtml(taskPath)}</span>
            <div style="display:flex;gap:4px;">
              <button onclick="openDrawer('${escapeAttr(n.id)}')">看全文</button>
              ${approveBtn}
              <button onclick="copyCmd('${escapeAttr(n.id)}')" title="复制接棒启动指令">接棒</button>
              ${n.auto ? '' : `<button onclick="openModal('${escapeAttr(n.id)}')">改</button><button onclick="delNote('${escapeAttr(n.id)}')">删</button>`}
            </div>
          </div>
        `;
        colEl.appendChild(card);
      }
      if (col.id === 'done' && items.length > limit) {
        const more = document.createElement('button');
        more.className = 'fold-btn';
        more.textContent = `展开其余 ${items.length - limit} 张历史归档 ▾`;
        more.onclick = () => { showAllDone = true; render(); };
        colEl.appendChild(more);
      } else if (col.id === 'done' && showAllDone && items.length > DONE_VISIBLE_DEFAULT && !kw) {
        const less = document.createElement('button');
        less.className = 'fold-btn';
        less.textContent = '收起早期归档 ▴';
        less.onclick = () => { showAllDone = false; render(); };
        colEl.appendChild(less);
      }
    }
    board.appendChild(colEl);
  }
}

/* Lightweight offline Markdown renderer for drawer */
function renderMarkdown(md) {
  if (!md) return '<p style="color:#6c665d;">该阶段文档尚未落盘。</p>';
  let src = escapeHtml(md).replace(/\r\n/g, '\n');
  const blocks = [];
  src = src.replace(/```[^\n]*\n([\s\S]*?)```/g, (_, code) => {
    blocks.push(`<pre><code>${code}</code></pre>`);
    return `@@BLOCK${blocks.length - 1}@@`;
  });
  const lines = src.split('\n');
  let html = '', inUl = false;
  for (const line of lines) {
    if (/^@@BLOCK\d+@@$/.test(line.trim())) {
      if (inUl) { html += '</ul>'; inUl = false; }
      html += line.trim();
      continue;
    }
    let s = line
      .replace(/`([^`]+)`/g, '<code>$1</code>')
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    if (/^###\s+/.test(s)) { if (inUl) { html += '</ul>'; inUl = false; } html += `<h3>${s.replace(/^###\s+/, '')}</h3>`; }
    else if (/^##\s+/.test(s)) { if (inUl) { html += '</ul>'; inUl = false; } html += `<h2>${s.replace(/^##\s+/, '')}</h2>`; }
    else if (/^#\s+/.test(s)) { if (inUl) { html += '</ul>'; inUl = false; } html += `<h1>${s.replace(/^#\s+/, '')}</h1>`; }
    else if (/^&gt;\s?/.test(s)) { if (inUl) { html += '</ul>'; inUl = false; } html += `<blockquote>${s.replace(/^&gt;\s?/, '')}</blockquote>`; }
    else if (/^[-*]\s+/.test(s)) { if (!inUl) { html += '<ul>'; inUl = true; } html += `<li>${s.replace(/^[-*]\s+/, '')}</li>`; }
    else if (!s.trim()) { if (inUl) { html += '</ul>'; inUl = false; } }
    else { if (inUl) { html += '</ul>'; inUl = false; } html += `<p>${s}</p>`; }
  }
  if (inUl) html += '</ul>';
  return html.replace(/@@BLOCK(\d+)@@/g, (_, i) => blocks[Number(i)]);
}

function openDrawer(id, preferredFile = null) {
  const n = notes.find(x => x.id === id);
  if (!n) return;
  activeDrawerId = id;
  document.getElementById('dTitle').textContent = (n.auto ? '⚡ ' : '') + n.title;
  document.getElementById('dMeta').innerHTML = [
    n.project ? `<span class="tag proj">${escapeHtml(n.project)}</span>` : '',
    n.branch ? `<span class="tag branch">${escapeHtml(n.branch)}</span>` : '',
    `<span class="tag">${escapeHtml(n.roles)}</span>`,
    n.updated_at ? `<span class="tag">${escapeHtml(n.updated_at)}</span>` : ''
  ].join('');
  document.getElementById('dPath').textContent = `.ai-tasks/${n.slug || n.id}/`;
  document.getElementById('dCopyRelay').onclick = () => copyCmd(id);
  document.getElementById('dCopyApprove').onclick = () => copyApprove(id);

  const avail = STAGES.filter(st => n.docs && n.docs[st.file]);
  activeDrawerTab = preferredFile || (avail.length ? avail[avail.length - 1].file : 'summary');
  drawDrawerTab(n);

  document.getElementById('drawerMask').classList.add('open');
  document.getElementById('drawer').classList.add('open');
}

function drawDrawerTab(n) {
  const tabsEl = document.getElementById('dTabs');
  const allTabs = [{ file: 'summary', label: '摘要总览' }, ...STAGES];
  tabsEl.innerHTML = allTabs.map(t => {
    const has = t.file === 'summary' || Boolean(n.docs && n.docs[t.file]);
    const cls = `dtab${has ? ' has' : ''}${activeDrawerTab === t.file ? ' active' : ''}`;
    return `<button class="${cls}" onclick="switchDrawerTab('${t.file}')">${t.label}${t.file !== 'summary' ? (has ? ' ✓' : '') : ''}</button>`;
  }).join('');

  const body = document.getElementById('dBody');
  if (activeDrawerTab === 'summary') {
    body.innerHTML = `<h2>任务摘要</h2><p style="white-space:pre-wrap;">${escapeHtml(n.desc || '暂无摘要')}</p>`;
  } else {
    body.innerHTML = renderMarkdown((n.docs || {})[activeDrawerTab] || '');
  }
}

function switchDrawerTab(file) {
  const n = notes.find(x => x.id === activeDrawerId);
  if (!n) return;
  activeDrawerTab = file;
  drawDrawerTab(n);
}

function closeDrawer() {
  activeDrawerId = null;
  document.getElementById('drawerMask').classList.remove('open');
  document.getElementById('drawer').classList.remove('open');
}

function openModal(id = '') {
  const modal = document.getElementById('noteModal');
  const n = notes.find(x => x.id === id);
  document.getElementById('modalTitle').textContent = n ? '编辑便签' : '新建便签';
  document.getElementById('fId').value = n ? n.id : '';
  document.getElementById('fTitle').value = n ? n.title : '';
  document.getElementById('fSlug').value = n ? n.slug : new Date().toISOString().slice(0,10).replace(/-/g,'') + '-';
  document.getElementById('fBranch').value = n ? n.branch : '';
  document.getElementById('fRoles').value = n ? n.roles : 'Antigravity → Codex(只读)';
  document.getElementById('fColor').value = n ? normColor(n.color) : 'yellow';
  document.getElementById('fCol').value = n ? n.col : 'todo';
  document.getElementById('fDesc').value = n ? n.desc : '';
  modal.showModal();
}

function saveNote(e) {
  e.preventDefault();
  const id = document.getElementById('fId').value || ('n' + Date.now());
  const data = {
    id, auto: false, project: window.BOARD_PROJECT || '',
    title: document.getElementById('fTitle').value.trim(),
    slug: document.getElementById('fSlug').value.trim() || id,
    branch: document.getElementById('fBranch').value.trim(),
    roles: document.getElementById('fRoles').value,
    color: document.getElementById('fColor').value,
    col: document.getElementById('fCol').value,
    desc: document.getElementById('fDesc').value.trim(),
    files: [], docs: {},
    updated_at: new Date().toISOString().slice(0,16).replace('T',' ')
  };
  const idx = notes.findIndex(x => x.id === id);
  if (idx >= 0) notes[idx] = data; else notes.unshift(data);
  persist(); render();
  document.getElementById('noteModal').close();
  toast('便签已保存');
}

function delNote(id) {
  if (!confirm('删除这张便签？')) return;
  notes = notes.filter(x => x.id !== id);
  persist(); render();
}

function copyCmd(id) {
  const n = notes.find(x => x.id === id);
  if (!n) return;
  const cmd = `按 dual-agent-workbench 工作流接棒任务「${n.title}」：先读 .ai-tasks/${n.slug}/ 下已有文件（01_context/02_plan/03_review/04_delivery），基线 ${n.branch || '当前分支'}，角色 ${n.roles}。每阶段用中文更新 meta.json 并同步 board_data.js。`;
  navigator.clipboard.writeText(cmd).then(() => toast('已复制 AI 接棒指令'));
}

function copyApprove(id) {
  const n = notes.find(x => x.id === id);
  if (!n) return;
  const cmd = `任务「${n.title}」（.ai-tasks/${n.slug}/，基线 ${n.branch || '当前分支'}）我已复核通过：请按确认流程推送/收尾，将 meta.json 标为 done（绿色）并执行 sync_board.py 归档。`;
  navigator.clipboard.writeText(cmd).then(() => toast('已复制放行/归档指令'));
}

function exportJSON() {
  const blob = new Blob([JSON.stringify(notes, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'tasks.json';
  a.click();
}

function importJSON(e) {
  const f = e.target.files[0];
  if (!f) return;
  const r = new FileReader();
  r.onload = () => {
    try {
      const arr = JSON.parse(r.result);
      if (Array.isArray(arr)) { notes = arr; persist(); render(); toast('已导入便签'); }
    } catch { toast('JSON 格式无效'); }
  };
  r.readAsText(f);
}

/* Serverless 5s hot-reload via dynamic <script> tag */
function toggleAutoSync() {
  autoSyncOn = !autoSyncOn;
  const btn = document.getElementById('autoBtn');
  btn.textContent = autoSyncOn ? '🔄 自动同步 5s' : '⏸ 自动同步关';
  btn.classList.toggle('toggle-on', autoSyncOn);
}

function snapshotSigs() {
  const map = {};
  for (const n of notes) map[n.id] = `${n.col}|${n.updated_at}|${n.desc}|${(n.files||[]).join(',')}`;
  return map;
}

function pollData() {
  if (!autoSyncOn) return;
  const s = document.createElement('script');
  s.src = './board_data.js?t=' + Date.now();
  s.onload = () => {
    s.remove();
    const stamp = String(window.BOARD_SYNCED_AT || '');
    if (stamp && stamp === lastSyncStamp) return;
    const prev = knownSignatures;
    loadState();
    const curr = snapshotSigs();
    const changed = new Set(Object.keys(curr).filter(k => prev[k] && prev[k] !== curr[k]));
    lastSyncStamp = stamp;
    knownSignatures = curr;
    if (!document.getElementById('noteModal').open) {
      render(changed);
      if (activeDrawerId) {
        const n = notes.find(x => x.id === activeDrawerId);
        if (n) drawDrawerTab(n);
      }
      if (changed.size) toast(`看板已热更新（${changed.size} 项变化）`);
    }
  };
  s.onerror = () => s.remove();
  document.head.appendChild(s);
}

document.getElementById('searchInput').addEventListener('input', () => render());
document.querySelectorAll('.cdot').forEach(btn => {
  btn.onclick = () => {
    filterColor = btn.dataset.c;
    document.querySelectorAll('.cdot').forEach(b => b.classList.toggle('active', b === btn));
    render();
  };
});
document.addEventListener('keydown', e => {
  const tag = (e.target && e.target.tagName) || '';
  if (e.key === 'Escape') { closeDrawer(); if (document.getElementById('noteModal').open) document.getElementById('noteModal').close(); }
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
  if (e.key === '/') { e.preventDefault(); document.getElementById('searchInput').focus(); }
  if (e.key.toLowerCase() === 'n') { e.preventDefault(); openModal(); }
});

loadState();
lastSyncStamp = String(window.BOARD_SYNCED_AT || '');
knownSignatures = snapshotSigs();
render();
setInterval(pollData, 5000);
</script>
</body>
</html>
"""


def infer_col(task_dir: Path) -> str:
    if (task_dir / "04_delivery.md").exists():
        return "done"
    if (task_dir / "03_review.md").exists():
        return "review"
    if (task_dir / "02_plan.md").exists():
        return "discuss"
    return "todo"


def first_non_heading(md_path: Path) -> str:
    if not md_path.exists():
        return ""
    for line in md_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip().lstrip(">").strip()
        if s and not s.startswith("#") and not s.startswith("- **"):
            return s[:160]
    return ""


def read_doc(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="ignore")
    if len(text) > MAX_DOC_CHARS:
        return text[:MAX_DOC_CHARS] + "\n\n...(内容过长已截断，请直接打开原文件查看)"
    return text


def collect_notes(root: Path, project: str = ""):
    notes = []
    if not root.exists():
        return notes
    for d in sorted(root.iterdir(), reverse=True):
        if not d.is_dir() or d.name.startswith("_") or d.name.startswith("."):
            continue
        meta_p = d / "meta.json"
        meta = {}
        if meta_p.exists():
            try:
                meta = json.loads(meta_p.read_text(encoding="utf-8"))
            except Exception:
                meta = {}
        col = meta.get("col") or infer_col(d)
        color = meta.get("color") or (
            "green" if col == "done" else ("blue" if col == "discuss" else "yellow")
        )
        docs = {}
        files = []
        for fname in DOC_FILES:
            fp = d / fname
            if fp.exists():
                files.append(fname)
                docs[fname] = read_doc(fp)
        summary = meta.get("summary") or first_non_heading(d / "04_delivery.md") or first_non_heading(d / "01_context.md")
        mtime = datetime.fromtimestamp(d.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        note_id = f"auto:{project}:{d.name}" if project else f"auto:{d.name}"
        notes.append({
            "id": note_id,
            "auto": True,
            "project": project,
            "slug": d.name,
            "title": meta.get("title") or d.name,
            "col": col,
            "color": color,
            "branch": meta.get("branch", ""),
            "roles": meta.get("roles", "主笔 → 只读审查"),
            "desc": summary,
            "summary": summary,
            "files": files,
            "docs": docs,
            "updated_at": meta.get("updated_at") or mtime,
        })
    return notes


def emit_board(root: Path, notes: list, project: str, force_html: bool = False):
    root.mkdir(parents=True, exist_ok=True)
    synced_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    board_html = root / "board.html"
    if force_html or not board_html.exists():
        board_html.write_text(BOARD_HTML, encoding="utf-8")

    out = root / "board_data.js"
    notes_json = json.dumps(notes, ensure_ascii=False, indent=2)
    payload = (
        "// Auto-generated by sync_board.py -- do not edit by hand.\n"
        f"window.BOARD_PROJECT = {json.dumps(project, ensure_ascii=False)};\n"
        f"window.BOARD_SYNCED_AT = {json.dumps(synced_at, ensure_ascii=False)};\n"
        f"window.BOARD_AUTO_NOTES = {notes_json};\n"
        "window.BOARD_DATA = window.BOARD_AUTO_NOTES;\n"
    )
    out.write_text(payload, encoding="utf-8")
    return out, board_html


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT, help="Target .ai-tasks directory")
    ap.add_argument("--force-html", action="store_true", help="Overwrite existing board.html")
    args = ap.parse_args()

    root = args.root.resolve()
    project = root.parent.name if root.name == ".ai-tasks" else root.name
    notes = collect_notes(root, project=project)
    out, board_html = emit_board(root, notes, project, force_html=args.force_html)
    print(f"Synced {len(notes)} task(s) -> {out} (board.html ready: {board_html})")


if __name__ == "__main__":
    main()
