#!/usr/bin/env python3
"""Scan .ai-tasks/<slug>/ folders, emit board_data.js, and auto-create board.html."""
import argparse
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT_NAME = ROOT.parent.name if ROOT.name == ".ai-tasks" else ROOT.name

BOARD_HTML = r"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dual-Agent Task Board</title>
<style>
  :root {
    --bg:#0d1117; --panel:#161b22; --card:#1c2330; --border:#30363d;
    --text:#e6edf3; --muted:#8b949e; --accent:#58a6ff;
    --blue:#388bfd; --green:#3fb950; --yellow:#d29922; --red:#f85149; --purple:#a371f7;
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--text); font:14px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; }
  header {
    position:sticky; top:0; z-index:10; background:#0d1117ee; backdrop-filter:blur(8px);
    border-bottom:1px solid var(--border); padding:14px 20px;
    display:flex; align-items:center; gap:12px; flex-wrap:wrap;
  }
  h1 { margin:0; font-size:18px; letter-spacing:.2px; }
  .pill { font:12px/1.2 ui-monospace,Consolas,monospace; padding:4px 8px; border-radius:999px; background:#21262d; color:var(--muted); border:1px solid var(--border); }
  .spacer { margin-left:auto; }
  input[type=search], input[type=text], select, textarea {
    background:#0d1117; color:var(--text); border:1px solid var(--border); border-radius:8px; padding:7px 10px; font:inherit;
  }
  button {
    background:#21262d; color:var(--text); border:1px solid var(--border); border-radius:8px;
    padding:7px 12px; font:inherit; font-weight:600; cursor:pointer;
  }
  button:hover { border-color:var(--accent); }
  button.primary { background:#1f6feb; border-color:#388bfd; }
  main { display:grid; grid-template-columns:repeat(4,minmax(260px,1fr)); gap:14px; padding:18px 20px 36px; align-items:start; }
  @media (max-width:1100px) { main { grid-template-columns:repeat(2,minmax(240px,1fr)); } }
  @media (max-width:640px) { main { grid-template-columns:1fr; } }
  .col { background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:12px; min-height:240px; }
  .col-head { display:flex; align-items:center; justify-content:space-between; margin:0 0 10px; padding-bottom:8px; border-bottom:1px solid var(--border); }
  .col-head h2 { margin:0; font-size:14px; font-weight:700; }
  .cards { display:flex; flex-direction:column; gap:10px; }
  .card {
    background:var(--card); border:1px solid var(--border); border-left:4px solid var(--blue);
    border-radius:10px; padding:11px 12px; display:flex; flex-direction:column; gap:6px;
  }
  .card[data-color=green] { border-left-color:var(--green); }
  .card[data-color=yellow] { border-left-color:var(--yellow); }
  .card[data-color=red] { border-left-color:var(--red); }
  .card[data-color=purple] { border-left-color:var(--purple); }
  .card-top { display:flex; align-items:flex-start; justify-content:space-between; gap:8px; }
  .card-title { font-weight:700; font-size:14px; word-break:break-word; }
  .meta { display:flex; flex-wrap:wrap; gap:6px; }
  .tag { font:11px/1.2 ui-monospace,Consolas,monospace; padding:2px 6px; border-radius:6px; background:#0d1117; color:#9ecbff; border:1px solid #2b3441; }
  .tag.role { color:#b8e994; }
  .desc { margin:0; color:#c9d1d9; font-size:13px; white-space:pre-wrap; word-break:break-word; }
  .files { display:flex; flex-wrap:wrap; gap:6px; margin-top:2px; }
  .files a { font:11px/1.2 ui-monospace,Consolas,monospace; color:var(--accent); text-decoration:none; background:#0d1117; padding:2px 6px; border-radius:5px; border:1px solid #263345; }
  .files a:hover { text-decoration:underline; border-color:var(--accent); }
  .foot { display:flex; justify-content:space-between; align-items:center; font-size:11px; color:var(--muted); margin-top:2px; }
  .del { background:none; border:none; color:var(--muted); padding:0 4px; font-size:12px; }
  .del:hover { color:var(--red); }
  .empty { color:var(--muted); font-size:12px; text-align:center; padding:18px 8px; border:1px dashed var(--border); border-radius:8px; }
  dialog { background:var(--panel); color:var(--text); border:1px solid var(--border); border-radius:12px; width:min(460px,92vw); padding:16px; }
  dialog::backdrop { background:#00000099; }
  .form { display:flex; flex-direction:column; gap:10px; }
  .form-row { display:flex; gap:8px; }
  .form-row > * { flex:1; }
</style>
</head>
<body>
<header>
  <h1 id="project">Dual-Agent Task Board</h1>
  <span class="pill" id="synced">未同步</span>
  <span class="pill" id="total">0 项任务</span>
  <div class="spacer"></div>
  <input id="q" type="search" placeholder="筛选标题 / 分支 / 摘要...">
  <button id="addBtn">+ 本地便签</button>
  <button class="primary" onclick="location.reload()">刷新 (F5)</button>
</header>
<main id="board"></main>

<dialog id="dlg">
  <form method="dialog" class="form" id="noteForm">
    <h3 style="margin:0">新增本地便签（仅保存在当前浏览器）</h3>
    <input id="fTitle" type="text" placeholder="任务标题" required>
    <div class="form-row">
      <select id="fCol">
        <option value="todo">待办 / Todo</option>
        <option value="discuss">方案 / Discuss</option>
        <option value="review">审查 / Review</option>
        <option value="done">已交付 / Done</option>
      </select>
      <select id="fColor">
        <option value="yellow">黄色</option>
        <option value="blue">蓝色</option>
        <option value="green">绿色</option>
        <option value="purple">紫色</option>
        <option value="red">红色</option>
      </select>
    </div>
    <input id="fBranch" type="text" placeholder="分支（可选）">
    <textarea id="fDesc" rows="3" placeholder="备注 / 下一步计划"></textarea>
    <div class="form-row">
      <button type="button" onclick="dlg.close()">取消</button>
      <button type="submit" class="primary">保存</button>
    </div>
  </form>
</dialog>

<script src="board_data.js"></script>
<script>
const COLS = [
  { key: "todo",    label: "待办 / Todo" },
  { key: "discuss", label: "方案与实现 / Discuss" },
  { key: "review",  label: "交叉审查 / Review" },
  { key: "done",    label: "已交付 / Done" },
];
const STORE_KEY = "dual_agent_board_local::" + location.pathname;

function normCol(c) {
  const v = String(c || "todo").toLowerCase();
  if (["done", "delivered", "closed"].includes(v)) return "done";
  if (["review", "audit", "verify"].includes(v)) return "review";
  if (["discuss", "plan", "doing", "in_progress", "implement"].includes(v)) return "discuss";
  return "todo";
}

function normRoles(r) {
  if (!r) return "";
  return Array.isArray(r) ? r.join(" / ") : String(r);
}

function loadAuto() {
  const raw = window.BOARD_AUTO_NOTES || window.BOARD_DATA || [];
  return raw.map(n => ({
    id: n.id || ("auto:" + (n.slug || n.title)),
    auto: n.auto !== false,
    slug: n.slug || (String(n.id || "").replace(/^auto:/, "")),
    title: n.title || n.slug || "Untitled",
    col: normCol(n.col),
    color: n.color || "blue",
    branch: n.branch || "",
    roles: normRoles(n.roles),
    desc: n.desc || n.summary || "",
    files: Array.isArray(n.files) ? n.files : [],
    updated_at: n.updated_at || "",
  }));
}

function loadLocal() {
  try { return JSON.parse(localStorage.getItem(STORE_KEY) || "[]"); }
  catch { return []; }
}
function saveLocal(items) { localStorage.setItem(STORE_KEY, JSON.stringify(items)); }

function esc(s) {
  return String(s || "").replace(/[&<>"']/g, m => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[m]));
}

function render() {
  const proj = window.BOARD_PROJECT || "Dual-Agent Task Board";
  document.title = proj + " · Task Board";
  document.getElementById("project").textContent = proj + " · 任务看板";
  document.getElementById("synced").textContent = "同步: " + (window.BOARD_SYNCED_AT || "已加载");

  const kw = document.getElementById("q").value.trim().toLowerCase();
  const all = [...loadAuto(), ...loadLocal()];
  const filtered = kw ? all.filter(n =>
    (n.title + " " + n.branch + " " + n.roles + " " + n.desc + " " + n.slug).toLowerCase().includes(kw)
  ) : all;

  document.getElementById("total").textContent = filtered.length + " 项任务";
  const board = document.getElementById("board");
  board.innerHTML = "";

  for (const c of COLS) {
    const items = filtered.filter(n => n.col === c.key);
    const sec = document.createElement("section");
    sec.className = "col";
    sec.innerHTML = `<div class="col-head"><h2>${c.label}</h2><span class="pill">${items.length}</span></div>`;
    const list = document.createElement("div");
    list.className = "cards";
    if (!items.length) {
      list.innerHTML = `<div class="empty">暂无任务</div>`;
    } else {
      for (const n of items) {
        const card = document.createElement("article");
        card.className = "card";
        card.dataset.color = n.color;
        const filesHtml = (n.files && n.files.length && n.slug)
          ? `<div class="files">${n.files.map(f => `<a href="${encodeURI(n.slug + "/" + f)}" target="_blank">${esc(f)}</a>`).join("")}</div>`
          : "";
        const delBtn = n.auto ? "" : `<button class="del" title="删除本地便签" data-del="${esc(n.id)}">✕</button>`;
        card.innerHTML = `
          <div class="card-top">
            <div class="card-title">${esc(n.title)}</div>
            ${delBtn}
          </div>
          <div class="meta">
            ${n.branch ? `<span class="tag">${esc(n.branch)}</span>` : ""}
            ${n.roles ? `<span class="tag role">${esc(n.roles)}</span>` : ""}
          </div>
          ${n.desc ? `<p class="desc">${esc(n.desc)}</p>` : ""}
          ${filesHtml}
          <div class="foot">
            <span>${esc(n.slug || "local")}</span>
            <span>${esc(n.updated_at)}</span>
          </div>`;
        list.appendChild(card);
      }
    }
    sec.appendChild(list);
    board.appendChild(sec);
  }

  board.querySelectorAll("[data-del]").forEach(btn => {
    btn.onclick = () => {
      saveLocal(loadLocal().filter(x => x.id !== btn.dataset.del));
      render();
    };
  });
}

document.getElementById("q").addEventListener("input", render);
const dlg = document.getElementById("dlg");
document.getElementById("addBtn").onclick = () => { document.getElementById("noteForm").reset(); dlg.showModal(); };
document.getElementById("noteForm").onsubmit = e => {
  e.preventDefault();
  const items = loadLocal();
  items.unshift({
    id: "local:" + Date.now(),
    auto: false,
    slug: "",
    title: document.getElementById("fTitle").value.trim(),
    col: document.getElementById("fCol").value,
    color: document.getElementById("fColor").value,
    branch: document.getElementById("fBranch").value.trim(),
    roles: "手工便签",
    desc: document.getElementById("fDesc").value.trim(),
    files: [],
    updated_at: new Date().toISOString().slice(0, 16).replace("T", " "),
  });
  saveLocal(items);
  dlg.close();
  render();
};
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
        mtime = datetime.fromtimestamp(d.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        notes.append({
            "id": "auto:" + d.name,
            "auto": True,
            "slug": d.name,
            "title": meta.get("title") or d.name,
            "col": col,
            "color": color,
            "branch": meta.get("branch", ""),
            "roles": meta.get("roles", "Antigravity -> Codex(只读)"),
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
