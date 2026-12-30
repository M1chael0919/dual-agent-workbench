#!/usr/bin/env python3
"""Scan .ai-tasks/<slug>/ folders, emit board_data.js, and auto-create board.html."""
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent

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
    gap: 12px;
    padding: 16px 24px;
    background: #fffdf8;
    border-bottom: 1px solid #e1dad0;
    position: sticky;
    top: 0;
    z-index: 10;
  }
  .brand h1 { margin: 0; font-size: 18px; letter-spacing: 0.2px; }
  .brand p { margin: 2px 0 0; font-size: 12px; color: var(--muted); }
  .toolbar { display: flex; gap: 8px; flex-wrap: wrap; }
  button {
    border: 1px solid #d5cdc0;
    background: #fff;
    color: var(--ink);
    padding: 7px 12px;
    border-radius: 8px;
    font-size: 13px;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  button:hover { background: #f5f1e8; transform: translateY(-1px); }
  button.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  button.primary:hover { background: #224b6e; }
  main {
    display: grid;
    grid-template-columns: repeat(4, minmax(260px, 1fr));
    gap: 16px;
    padding: 20px 24px 36px;
    overflow-x: auto;
  }
  .col {
    background: var(--panel);
    border-radius: 14px;
    padding: 12px;
    min-height: 72vh;
    display: flex;
    flex-direction: column;
    gap: 12px;
    border: 1px solid #dfd8cc;
  }
  .col.drag-over { outline: 2px dashed var(--accent); background: #e3ecf4; }
  .col-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 4px 6px;
    font-weight: 600;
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
  .note.yellow { background: var(--yellow); }
  .note.blue { background: var(--blue); }
  .note.green { background: var(--green); }
  .note.pink { background: var(--pink); }
  .note-title { font-weight: 700; font-size: 14px; margin: 0 0 6px; line-height: 1.35; }
  .note-desc { font-size: 12.5px; color: #3d3933; margin: 0 0 10px; white-space: pre-wrap; line-height: 1.45; }
  .meta { display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 8px; }
  .tag {
    font-size: 11px;
    padding: 2px 7px;
    border-radius: 6px;
    background: rgba(255,255,255,0.7);
    border: 1px solid rgba(0,0,0,0.08);
  }
  .tag.branch { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }
  .note-actions {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 6px;
    border-top: 1px dashed rgba(0,0,0,0.12);
    padding-top: 7px;
    font-size: 11.5px;
  }
  .note-actions button { padding: 3px 7px; font-size: 11px; border-radius: 6px; }
  dialog {
    border: none;
    border-radius: 14px;
    padding: 20px;
    width: min(480px, 92vw);
    box-shadow: 0 20px 50px rgba(0,0,0,0.22);
  }
  dialog::backdrop { background: rgba(20, 18, 15, 0.45); }
  .field { margin-bottom: 11px; }
  .field label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 4px; }
  .field input, .field textarea, .field select {
    width: 100%;
    padding: 8px 10px;
    border: 1px solid #d5cdc0;
    border-radius: 8px;
    font-size: 13px;
    font-family: inherit;
  }
  .row2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .dlg-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 14px; }
  .toast {
    position: fixed; bottom: 18px; right: 20px;
    background: #24221f; color: #fff; padding: 8px 14px;
    border-radius: 8px; font-size: 12.5px; opacity: 0; pointer-events: none;
    transition: opacity 0.2s ease;
  }
  .toast.show { opacity: 1; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1 id="boardTitle">📌 双 Agent 便签看板</h1>
    <p id="boardSub">铁律：1 张便签 = 1 条基线分支 = 1 个写手 + 1 个只读审查者（所有上下文落盘 .ai-tasks/&lt;id&gt;/）</p>
  </div>
  <div class="toolbar">
    <button class="primary" onclick="openModal()">+ 新建便签</button>
    <button onclick="exportJSON()">导出 JSON</button>
    <button onclick="document.getElementById('importFile').click()">导入 JSON</button>
    <input id="importFile" type="file" accept=".json" style="display:none" onchange="importJSON(event)" />
  </div>
</header>

<main id="board"></main>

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
        <option value="todo">待办便签</option>
        <option value="discuss">方案讨论中（≤2轮）</option>
        <option value="review">改码与 Diff 互审</option>
        <option value="done">已上线归档</option>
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
  { id: 'todo', title: '📝 待办便签' },
  { id: 'discuss', title: '💬 方案讨论中（≤2轮）' },
  { id: 'review', title: '🔍 改码与 Diff 互审' },
  { id: 'done', title: '✅ 已上线归档' }
];

const STORAGE_KEY = 'dual_agent_sticky_board_v1::' + location.pathname;
const COL_OVERRIDE_KEY = 'dual_agent_sticky_cols_v1::' + location.pathname;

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
  if (!r) return 'Antigravity → Codex(只读)';
  return Array.isArray(r) ? r.join(' → ') : String(r);
}

if (window.BOARD_PROJECT) {
  document.title = `双 Agent 便签看板 · ${window.BOARD_PROJECT}`;
  document.getElementById('boardTitle').textContent = `📌 双 Agent 便签看板 · ${window.BOARD_PROJECT}`;
}
if (window.BOARD_SYNCED_AT) {
  document.getElementById('boardSub').textContent =
    `铁律：1 张便签 = 1 条基线分支 = 1 个写手 + 1 个只读审查者（上次同步：${window.BOARD_SYNCED_AT}）`;
}

let colOverrides = {};
try { colOverrides = JSON.parse(localStorage.getItem(COL_OVERRIDE_KEY) || '{}') || {}; } catch {}

let localNotes = [];
try { localNotes = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]') || []; } catch {}

const rawAuto = Array.isArray(window.BOARD_AUTO_NOTES)
  ? window.BOARD_AUTO_NOTES
  : (Array.isArray(window.BOARD_DATA) ? window.BOARD_DATA : []);

const autoNotes = rawAuto.map(n => {
  const slug = n.slug || String(n.id || '').replace(/^auto:/, '');
  const id = n.id || ('auto:' + slug);
  return {
    id,
    auto: true,
    slug,
    title: n.title || slug,
    col: colOverrides[id] ? normCol(colOverrides[id]) : normCol(n.col),
    color: normColor(n.color),
    branch: n.branch || '',
    roles: normRoles(n.roles),
    desc: n.desc || n.summary || '',
    updated_at: n.updated_at || ''
  };
});

// Merge: auto-synced tasks from .ai-tasks/<slug>/ take precedence over matching slugs
const autoSlugs = new Set(autoNotes.map(n => n.slug));
let notes = [...autoNotes, ...localNotes.filter(n => !n.auto && !autoSlugs.has(n.slug))];

function persist() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(notes.filter(n => !n.auto)));
  localStorage.setItem(COL_OVERRIDE_KEY, JSON.stringify(colOverrides));
}

function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 2000);
}

function render() {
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
        if (n.auto) colOverrides[n.id] = col.id;
        persist();
        render();
      }
    };

    const items = notes.filter(n => n.col === col.id);
    colEl.innerHTML = `<div class="col-head"><span>${col.title}</span><span class="count">${items.length}</span></div>`;

    for (const n of items) {
      const card = document.createElement('article');
      card.className = `note ${normColor(n.color)}`;
      card.draggable = true;
      card.ondragstart = e => e.dataTransfer.setData('text/plain', n.id);
      const taskPath = `.ai-tasks/${n.slug || n.id}/`;
      card.innerHTML = `
        <div class="note-title">${n.auto ? '⚡ ' : ''}${escapeHtml(n.title)}</div>
        <div class="meta">
          ${n.branch ? `<span class="tag branch">${escapeHtml(n.branch)}</span>` : ''}
          <span class="tag">${escapeHtml(n.roles || '')}</span>
          ${n.updated_at ? `<span class="tag">${escapeHtml(n.updated_at)}</span>` : ''}
        </div>
        ${n.desc ? `<div class="note-desc">${escapeHtml(n.desc)}</div>` : ''}
        <div class="note-actions">
          <span style="color:#5b554c;font-family:monospace;">${escapeHtml(taskPath)}</span>
          <div style="display:flex;gap:4px;">
            <button onclick="copyCmd('${escapeAttr(n.id)}')" title="复制接棒启动指令">复制接棒指令</button>
            ${n.auto ? '' : `<button onclick="openModal('${escapeAttr(n.id)}')">编辑</button><button onclick="delNote('${escapeAttr(n.id)}')">删</button>`}
          </div>
        </div>
      `;
      colEl.appendChild(card);
    }
    board.appendChild(colEl);
  }
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function escapeAttr(s) { return String(s).replace(/'/g, "\\'"); }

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
    id,
    title: document.getElementById('fTitle').value.trim(),
    slug: document.getElementById('fSlug').value.trim() || id,
    branch: document.getElementById('fBranch').value.trim(),
    roles: document.getElementById('fRoles').value,
    color: document.getElementById('fColor').value,
    col: document.getElementById('fCol').value,
    desc: document.getElementById('fDesc').value.trim()
  };
  const idx = notes.findIndex(x => x.id === id);
  if (idx >= 0) notes[idx] = data; else notes.unshift(data);
  persist();
  render();
  document.getElementById('noteModal').close();
  toast('便签已保存');
}

function delNote(id) {
  if (!confirm('删除这张便签？')) return;
  notes = notes.filter(x => x.id !== id);
  persist();
  render();
}

function copyCmd(id) {
  const n = notes.find(x => x.id === id);
  if (!n) return;
  const cmd = `按 dual-agent-workbench 工作流接棒任务「${n.title}」：先读 .ai-tasks/${n.slug}/ 下已有文件（01_context/02_plan/03_review/04_delivery），基线 ${n.branch || '当前分支'}，角色 ${n.roles}。每完成一个阶段自动更新 meta.json 并同步 board_data.js。`;
  navigator.clipboard.writeText(cmd).then(() => toast('已复制 AI 接棒指令'));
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

render();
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


def collect_notes(root: Path):
    notes = []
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
        files = [f for f in ("01_context.md", "02_plan.md", "03_review.md", "04_delivery.md") if (d / f).exists()]
        summary = meta.get("summary") or first_non_heading(d / "04_delivery.md") or first_non_heading(d / "01_context.md")
        if files:
            summary = (summary + "\n" if summary else "") + "已落盘：" + " / ".join(files)
        mtime = datetime.fromtimestamp(d.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        notes.append({
            "id": "auto:" + d.name,
            "auto": True,
            "slug": d.name,
            "title": meta.get("title") or d.name,
            "col": col,
            "color": color,
            "branch": meta.get("branch", ""),
            "roles": meta.get("roles", "Antigravity → Codex(只读)"),
            "desc": summary,
            "summary": summary,
            "files": files,
            "updated_at": meta.get("updated_at") or mtime,
        })
    return notes


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT, help="Target .ai-tasks directory")
    ap.add_argument("--force-html", action="store_true", help="Overwrite existing board.html")
    args = ap.parse_args()

    root = args.root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    project = root.parent.name if root.name == ".ai-tasks" else root.name
    notes = collect_notes(root)
    synced_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    board_html = root / "board.html"
    if args.force_html or not board_html.exists():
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
    print(f"Synced {len(notes)} task(s) -> {out} (board.html ready: {board_html})")


if __name__ == "__main__":
    main()
