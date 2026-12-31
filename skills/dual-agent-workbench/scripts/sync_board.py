#!/usr/bin/env python3
"""Scan .ai-tasks/<slug>/ folders, emit board_data.js (with 01-04 docs & timestamps), and auto-create board.html."""
import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOC_FILES = ("01_context.md", "02_plan.md", "03_review.md", "04_delivery.md")
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".svg", ".gif"}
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
    --bg-grad: radial-gradient(circle at 20% 0%, #faf8f3 0%, #f4f1ea 70%);
    --surface: #fffdf8;
    --surface-2: #faf7f0;
    --surface-3: #f5f1e8;
    --panel: #ebe6dc;
    --frame-bg: #fbf8f1;
    --frame-col: #f1ece2;
    --border: #d5cdc0;
    --border-soft: #e1dad0;
    --ink: #24221f;
    --ink-2: #3d3933;
    --muted: #6c665d;
    --accent: #2c5f8a;
    --accent-hover: #224b6e;
    --accent-soft: #eef4f8;
    --accent-border: #cfe0ee;
    --canvas-bg: #f6f3ec;
    --canvas-dot: #cfc6b7;
    --canvas-ctrl-bg: rgba(255,253,248,0.92);
    --yellow: #fff3a8;
    --blue: #d7ecff;
    --green: #d8f5d6;
    --pink: #ffdce5;
    --note-border: rgba(0,0,0,0.07);
    --note-path: #5b554c;
    --tag-bg: rgba(255,255,255,0.74);
    --tag-border: rgba(0,0,0,0.08);
    --tag-proj-bg: #24221f;
    --tag-proj-ink: #fffdf8;
    --pill-bg: rgba(255,255,255,0.48);
    --pill-ink: #7a7369;
    --pill-done-bg: rgba(255,255,255,0.90);
    --pill-done-ink: #1d5a2e;
    --pill-done-border: rgba(29,90,46,0.28);
    --btn-bg: #fff;
    --btn-hover: #f5f1e8;
    --input-bg: #faf8f3;
    --code-bg: #efeae0;
    --pre-bg: #24221f;
    --pre-ink: #f6f3ec;
    --edge-color: #2c5f8a;
    --edge-parallel: #a16207;
    --run-bg: #fff5d6;
    --run-ink: #92400e;
    --run-border: #eab308;
    --run-dot: #d97706;
    --run-ring: rgba(217, 119, 6, 0.42);
    --shadow: 0 6px 16px rgba(36, 34, 31, 0.10);
    --shadow-hover: 0 10px 22px rgba(36, 34, 31, 0.15);
  }
  /* Theme: Clean Minimalist (Miro / Linear Light) */
  body[data-theme="clean"] {
    --bg: #f7f8fa;
    --bg-grad: linear-gradient(180deg, #ffffff 0%, #f7f8fa 100%);
    --surface: #ffffff;
    --surface-2: #f9fafb;
    --surface-3: #f2f4f7;
    --panel: #f2f4f7;
    --frame-bg: #ffffff;
    --frame-col: #f6f7f9;
    --border: #d8dee6;
    --border-soft: #e6ebf0;
    --ink: #18202c;
    --ink-2: #425066;
    --muted: #68768a;
    --accent: #2563eb;
    --accent-hover: #1d4ed8;
    --accent-soft: #eff6ff;
    --accent-border: #bfdbfe;
    --canvas-bg: #fafbfc;
    --canvas-dot: #d6dce5;
    --canvas-ctrl-bg: rgba(255,255,255,0.94);
    --yellow: #ffffff;
    --blue: #ffffff;
    --green: #ffffff;
    --pink: #ffffff;
    --note-border: #e2e8f0;
    --note-path: #64748b;
    --tag-bg: #f4f6f9;
    --tag-border: #e2e8f0;
    --tag-proj-bg: #18202c;
    --tag-proj-ink: #ffffff;
    --pill-bg: #f8fafc;
    --pill-ink: #94a3b8;
    --pill-done-bg: #ecfdf5;
    --pill-done-ink: #047857;
    --pill-done-border: #a7f3d0;
    --btn-bg: #ffffff;
    --btn-hover: #f3f5f8;
    --input-bg: #f8fafc;
    --code-bg: #eef2f6;
    --edge-color: #2563eb;
    --edge-parallel: #7c3aed;
    --run-bg: #fef3c7;
    --run-ink: #92400e;
    --run-border: #f59e0b;
    --run-dot: #d97706;
    --run-ring: rgba(245, 158, 11, 0.42);
    --shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
    --shadow-hover: 0 10px 24px rgba(15, 23, 42, 0.11);
  }
  body[data-theme="clean"] .note { border-left-width: 4px; }
  body[data-theme="clean"] .note.yellow { border-left-color: #eab308; }
  body[data-theme="clean"] .note.blue   { border-left-color: #3b82f6; }
  body[data-theme="clean"] .note.green  { border-left-color: #10b981; }
  body[data-theme="clean"] .note.pink   { border-left-color: #f43f5e; }

  /* Theme: Dark Studio (Night Coding) */
  body[data-theme="dark"] {
    --bg: #0f141c;
    --bg-grad: radial-gradient(circle at 20% 0%, #161d29 0%, #0f141c 72%);
    --surface: #161d27;
    --surface-2: #1b2431;
    --surface-3: #222c3c;
    --panel: #151c26;
    --frame-bg: #161d27;
    --frame-col: #1c2533;
    --border: #2e3b4e;
    --border-soft: #253142;
    --ink: #eef2f8;
    --ink-2: #c6d0df;
    --muted: #8b99ae;
    --accent: #5ba4f5;
    --accent-hover: #4290ea;
    --accent-soft: #1a2d44;
    --accent-border: #2c4c73;
    --canvas-bg: #0f141c;
    --canvas-dot: #283548;
    --canvas-ctrl-bg: rgba(22,29,39,0.92);
    --yellow: #2e2918;
    --blue: #18293b;
    --green: #162c22;
    --pink: #351b25;
    --note-border: rgba(255,255,255,0.11);
    --note-path: #94a3b8;
    --tag-bg: rgba(15,20,28,0.55);
    --tag-border: rgba(255,255,255,0.11);
    --tag-proj-bg: #3b82f6;
    --tag-proj-ink: #ffffff;
    --pill-bg: rgba(15,20,28,0.38);
    --pill-ink: #8b99ae;
    --pill-done-bg: rgba(16,185,129,0.16);
    --pill-done-ink: #6ee7b7;
    --pill-done-border: rgba(52,211,153,0.35);
    --btn-bg: #1f2937;
    --btn-hover: #2a374a;
    --input-bg: #10161f;
    --code-bg: #253041;
    --pre-bg: #0b0f15;
    --pre-ink: #e2e8f0;
    --edge-color: #6cb4f5;
    --edge-parallel: #c084fc;
    --run-bg: #3b2d10;
    --run-ink: #fcd34d;
    --run-border: #b45309;
    --run-dot: #f59e0b;
    --run-ring: rgba(245, 158, 11, 0.50);
    --shadow: 0 8px 20px rgba(0, 0, 0, 0.36);
    --shadow-hover: 0 12px 26px rgba(0, 0, 0, 0.52);
  }
  body[data-theme="dark"] .note.yellow { border-color: rgba(234,179,8,0.35); }
  body[data-theme="dark"] .note.blue   { border-color: rgba(96,165,250,0.35); }
  body[data-theme="dark"] .note.green  { border-color: rgba(52,211,153,0.35); }
  body[data-theme="dark"] .note.pink   { border-color: rgba(244,114,182,0.40); }
  body[data-theme="dark"] .status-pill { background: rgba(15,20,28,0.65); color: #cbd5e1; border-color: rgba(255,255,255,0.14); }
  body[data-theme="dark"] .status-pill.done { color: #6ee7b7; border-color: rgba(52,211,153,0.35); }
  body[data-theme="dark"] .attn-badge { background: #3f1826; color: #fda4af; border-color: #7f2944; }
  body[data-theme="dark"] .note-actions button.approve { background: #143625; border-color: #2c7a52; color: #86efac; }
  body[data-theme="dark"] .quick-sticky input { background: #262216; border-color: #5c5130; color: var(--ink); }
  body[data-theme="dark"] .tl-node.hit { background: #143225; border-color: #2b7a52; color: #6ee7b7; }
  body[data-theme="dark"] .drawer-body blockquote { background: #1c2635; color: var(--ink-2); }
  body[data-theme="dark"] .cdot.pink { background: #f472b6; }
  body[data-theme="dark"] .cdot.yellow { background: #facc15; }
  body[data-theme="dark"] .cdot.blue { background: #60a5fa; }
  body[data-theme="dark"] .cdot.green { background: #34d399; }
  body[data-theme="clean"] .cdot.pink { background: #f43f5e; }
  body[data-theme="clean"] .cdot.yellow { background: #eab308; }
  body[data-theme="clean"] .cdot.blue { background: #3b82f6; }
  body[data-theme="clean"] .cdot.green { background: #10b981; }

  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    background: var(--bg-grad);
    color: var(--ink);
    min-height: 100vh;
    transition: background 0.2s ease, color 0.2s ease;
  }
  header {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    gap: 10px 14px; padding: 11px 22px; background: var(--surface);
    border-bottom: 1px solid var(--border-soft); position: sticky; top: 0; z-index: 25;
  }
  .brand h1 { margin: 0; font-size: 17px; letter-spacing: 0.2px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .brand p { margin: 2px 0 0; font-size: 12px; color: var(--muted); }
  .sync-badge {
    font-size: 11px; font-weight: 500; padding: 2px 8px; border-radius: 999px;
    background: var(--accent-soft); color: var(--accent); border: 1px solid var(--accent-border);
  }
  .mode-chip {
    font-size: 11px; font-weight: 600; padding: 2px 9px; border-radius: 999px;
    background: var(--surface-3); color: var(--ink-2); border: 1px solid var(--border);
    cursor: pointer;
  }
  .mode-chip:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); transform: none; }
  .attn-badge {
    font-size: 11px; font-weight: 700; padding: 2px 9px; border-radius: 999px;
    background: #ffe3ea; color: #a61e3c; border: 1px solid #f2b4c3; display: none;
  }
  .attn-badge.show { display: inline-block; }
  .run-badge {
    font-size: 11px; font-weight: 700; padding: 2px 9px; border-radius: 999px;
    background: var(--run-bg); color: var(--run-ink); border: 1px solid var(--run-border);
    display: none; align-items: center; gap: 5px; cursor: pointer;
  }
  .run-badge.show { display: inline-flex; }
  .run-badge.active { box-shadow: 0 0 0 2px var(--run-ring); }
  .live-dot {
    display: inline-block; width: 7px; height: 7px; border-radius: 50%;
    background: var(--run-dot); animation: livePulse 1.6s infinite; flex-shrink: 0;
  }
  @keyframes livePulse {
    0% { box-shadow: 0 0 0 0 var(--run-ring); transform: scale(1); }
    65% { box-shadow: 0 0 0 6px rgba(217,119,6,0); transform: scale(1.12); }
    100% { box-shadow: 0 0 0 0 rgba(217,119,6,0); transform: scale(1); }
  }
  .toolbar { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
  .search-box {
    border: 1px solid var(--border); background: var(--input-bg); color: var(--ink);
    padding: 6px 10px; border-radius: 8px; font-size: 12.5px; width: 195px;
  }
  .search-box:focus { outline: 2px solid var(--accent-border); background: var(--surface); }
  .color-filters { display: flex; gap: 4px; align-items: center; background: var(--surface-3); padding: 4px 7px; border-radius: 8px; border: 1px solid var(--border-soft); }
  .cdot {
    width: 15px; height: 15px; border-radius: 50%; border: 2px solid rgba(0,0,0,0.18);
    cursor: pointer; padding: 0; transition: transform 0.12s;
  }
  .cdot:hover { transform: scale(1.15); }
  .cdot.active { border-color: var(--ink); box-shadow: 0 0 0 2px var(--surface) inset; }
  .cdot.all { background: conic-gradient(#f472b6 0 90deg, #facc15 90deg 180deg, #60a5fa 180deg 270deg, #34d399 270deg); }
  .cdot.pink { background: var(--pink); }
  .cdot.yellow { background: var(--yellow); }
  .cdot.blue { background: var(--blue); }
  .cdot.green { background: var(--green); }
  .proj-bar { display: none; gap: 6px; flex-wrap: wrap; padding: 10px 22px 0; align-items: center; }
  .proj-bar.show { display: flex; }
  .proj-pill {
    font-size: 12px; padding: 4px 10px; border-radius: 999px;
    border: 1px solid var(--border); background: var(--surface); color: var(--ink); cursor: pointer;
  }
  .proj-pill.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  button {
    border: 1px solid var(--border); background: var(--btn-bg); color: var(--ink);
    padding: 6px 11px; border-radius: 8px; font-size: 12.5px; cursor: pointer;
    transition: all 0.15s ease;
  }
  button:hover { background: var(--btn-hover); transform: translateY(-1px); }
  button.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
  button.primary:hover { background: var(--accent-hover); }
  button.link-active { background: #fff0c2; border-color: #d7a62f; color: #6e4f00; font-weight: 700; }

  /* 4-Column Kanban */
  main.kanban {
    display: grid; grid-template-columns: repeat(4, minmax(265px, 1fr));
    gap: 16px; padding: 16px 22px 36px; overflow-x: auto;
  }
  .col {
    background: var(--panel); border-radius: 14px; padding: 12px; min-height: 70vh;
    display: flex; flex-direction: column; gap: 11px; border: 1px solid var(--border-soft);
  }
  .col.drag-over { outline: 2px dashed var(--accent); background: var(--accent-soft); }
  .col-head { display: flex; align-items: center; justify-content: space-between; padding: 4px 6px; font-weight: 700; font-size: 14px; }
  .count { font-size: 12px; background: rgba(128,128,128,0.16); padding: 2px 8px; border-radius: 999px; }

  /* Miro-Style Frames / Swimlanes */
  main.swimlane { display: flex; flex-direction: column; gap: 18px; padding: 16px 22px 40px; }
  .frame-box {
    background: var(--frame-bg); border: 1.5px solid var(--border); border-radius: 16px; padding: 14px 16px;
    box-shadow: var(--shadow);
  }
  .frame-head {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    padding-bottom: 10px; margin-bottom: 12px; border-bottom: 1px dashed var(--border);
  }
  .frame-title { font-size: 15px; font-weight: 700; display: flex; align-items: center; gap: 8px; }
  .frame-grid { display: grid; grid-template-columns: repeat(4, minmax(230px, 1fr)); gap: 12px; overflow-x: auto; }
  .frame-col {
    background: var(--frame-col); border-radius: 11px; padding: 9px; min-height: 140px;
    display: flex; flex-direction: column; gap: 9px; border: 1px solid var(--border-soft);
  }
  .frame-col-head { font-size: 12px; font-weight: 700; color: var(--muted); display: flex; justify-content: space-between; padding: 0 4px 4px; }

  /* Miro Freeform Dot-Grid Canvas */
  main.canvas-wrap { position: relative; height: calc(100vh - 108px); display: flex; flex-direction: column; overflow: hidden; padding: 0; }
  .canvas-controls {
    display: flex; gap: 6px; flex-wrap: wrap; align-items: center;
    background: var(--canvas-ctrl-bg); padding: 7px 18px;
    border-bottom: 1px solid var(--border-soft); flex-shrink: 0; z-index: 15;
  }
  .canvas-hint { font-size: 11.5px; color: var(--muted); margin-left: 4px; }
  .canvas-viewport {
    width: 100%; flex: 1; min-height: 0; overflow: auto; cursor: default;
    background-color: var(--canvas-bg);
    background-image: radial-gradient(var(--canvas-dot) 1.2px, transparent 1.2px);
    background-size: 22px 22px;
  }
  .canvas-viewport.space-pan { cursor: grab; }
  .canvas-viewport.panning { cursor: grabbing; user-select: none; }
  .select-box {
    position: absolute; z-index: 30; pointer-events: none; display: none;
    border: 1.5px solid var(--accent); background: rgba(44, 95, 138, 0.14);
    border-radius: 4px; box-shadow: 0 0 0 1px rgba(255,255,255,0.35) inset;
  }
  body[data-theme="dark"] .select-box { background: rgba(91, 164, 245, 0.18); }
  .canvas-node.selected .note {
    box-shadow: 0 0 0 2.5px var(--accent), 0 0 0 5px var(--accent-soft), var(--shadow-hover);
  }
  .sel-pill {
    font-size: 11.5px; font-weight: 700; padding: 3px 9px; border-radius: 999px;
    background: var(--accent-soft); color: var(--accent); border: 1px solid var(--accent-border);
    display: none; align-items: center; gap: 5px;
  }
  .sel-pill.show { display: inline-flex; }
  .canvas-stage {
    position: relative; width: 2200px; height: 1350px; transform-origin: 0 0;
  }
  .canvas-svg {
    position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; z-index: 2;
  }
  .canvas-arrow { fill: var(--edge-color); }
  .canvas-dot { fill: var(--edge-parallel); }
  .canvas-edge {
    fill: none; stroke: var(--edge-color); stroke-width: 2.3;
    pointer-events: stroke; cursor: pointer; opacity: 0.86;
    transition: stroke-width 0.12s ease, opacity 0.12s ease;
  }
  .canvas-edge.parallel {
    stroke: var(--edge-parallel); stroke-width: 2.1; stroke-dasharray: 6 5; opacity: 0.82;
  }
  .canvas-edge:hover { stroke: #ef4444; stroke-width: 3.4; opacity: 1; }
  .edge-legend {
    display: inline-flex; align-items: center; gap: 8px; font-size: 11.5px; color: var(--muted);
    padding-left: 6px; border-left: 1px solid var(--border);
  }
  .edge-legend i { display: inline-block; width: 16px; height: 0; vertical-align: middle; margin-right: 3px; }
  .edge-legend i.solid { border-top: 2.3px solid var(--edge-color); }
  .edge-legend i.dashed { border-top: 2.1px dashed var(--edge-parallel); }
  .canvas-node {
    position: absolute; width: 305px; z-index: 5; cursor: grab; user-select: none;
  }
  .canvas-node.is-compact { width: 208px; }
  .canvas-node.is-live-node { z-index: 8; }
  .canvas-node.linking-src { outline: 3px solid #eab308; border-radius: 11px; }

  /* Sticky Note Card */
  .note {
    border-radius: 10px; padding: 11px 13px; box-shadow: var(--shadow);
    cursor: grab; position: relative; transition: transform 0.12s ease, box-shadow 0.12s ease, opacity 0.15s ease;
    border: 1px solid var(--note-border);
  }
  .note.compact-done {
    padding: 8px 10px; opacity: 0.84; box-shadow: 0 3px 9px rgba(36, 34, 31, 0.08);
  }
  .note.compact-done:hover { opacity: 1; }
  .note.compact-done .note-head { margin-bottom: 4px; gap: 4px; }
  .note.compact-done .note-title { font-size: 12.4px; line-height: 1.3; }
  .note.compact-done .note-desc {
    font-size: 11.2px; line-height: 1.4; margin-bottom: 5px; -webkit-line-clamp: 2; color: var(--muted);
  }
  .note.compact-done .note-actions { padding-top: 4px; border-top-style: dotted; }
  .note.compact-done .tag.proj { font-size: 9.8px; padding: 1px 5px; }
  .note.compact-done .note-time { font-size: 10px; }
  .mini-done-mark { font-size: 11px; flex-shrink: 0; opacity: 0.88; }
  .note:hover { transform: translateY(-2px); box-shadow: var(--shadow-hover); }
  .note.is-running { box-shadow: 0 0 0 2.5px var(--run-ring), var(--shadow); }
  .note.is-running:hover { box-shadow: 0 0 0 2.5px var(--run-ring), var(--shadow-hover); }
  .live-pill {
    display: inline-flex; align-items: center; gap: 5px;
    font-size: 10.5px; font-weight: 700; padding: 2px 7px; border-radius: 999px; white-space: nowrap;
    background: var(--run-bg); color: var(--run-ink); border: 1px solid var(--run-border);
  }
  .live-step {
    display: flex; align-items: center; gap: 6px; font-size: 11.4px; font-weight: 600;
    color: var(--run-ink); background: var(--run-bg); border: 1px solid var(--run-border);
    border-radius: 7px; padding: 4px 8px; margin: 0 0 8px; line-height: 1.35;
  }
  .live-step span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .note.flash { animation: pulse 1.2s ease; }
  @keyframes pulse { 0% { box-shadow: 0 0 0 4px rgba(44,95,138,0.45); } 100% { box-shadow: var(--shadow); } }
  .note.yellow { background: var(--yellow); }
  .note.blue { background: var(--blue); }
  .note.green { background: var(--green); }
  .note.pink { background: var(--pink); }
  .note-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 6px; margin-bottom: 7px; }
  .note-title { font-weight: 700; font-size: 14px; line-height: 1.38; flex: 1; color: var(--ink); }
  .intervene-pill {
    font-size: 10.5px; font-weight: 700; padding: 2px 6px; border-radius: 999px; white-space: nowrap;
    background: #b92b4c; color: #fff; box-shadow: 0 0 0 0 rgba(185,43,76,0.5);
    animation: softBeat 2.2s infinite;
  }
  .intervene-pill.review { background: #b26b00; animation: none; }
  .status-pill {
    font-size: 10.5px; font-weight: 600; padding: 2px 6px; border-radius: 999px; white-space: nowrap;
    background: rgba(255,255,255,0.82); color: #4d473e; border: 1px solid rgba(0,0,0,0.10);
  }
  .status-pill.done { color: #1d5a2e; border-color: rgba(29,90,46,0.28); }
  @keyframes softBeat {
    0% { box-shadow: 0 0 0 0 rgba(185,43,76,0.45); }
    70% { box-shadow: 0 0 0 6px rgba(185,43,76,0); }
    100% { box-shadow: 0 0 0 0 rgba(185,43,76,0); }
  }
  .note-desc {
    font-size: 12.6px; color: var(--ink-2); margin: 0 0 9px; line-height: 1.54;
    display: -webkit-box; -webkit-line-clamp: 5; -webkit-box-orient: vertical; overflow: hidden;
    white-space: pre-wrap; word-break: break-word;
  }
  .note-thumb {
    position: relative; margin: 0 0 8px; border-radius: 8px; overflow: hidden;
    border: 1px solid var(--border); background: var(--surface); cursor: zoom-in;
    height: 102px; display: flex; align-items: center; justify-content: center;
  }
  .note-thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .note-thumb.is-svg img { object-fit: contain; padding: 4px; background: #ffffff; }
  .note-thumb-cap {
    position: absolute; left: 6px; bottom: 5px; max-width: calc(100% - 56px);
    font-size: 10.5px; font-weight: 600; padding: 2px 7px; border-radius: 999px;
    background: rgba(20, 24, 32, 0.76); color: #fff; white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis; backdrop-filter: blur(4px);
  }
  .note-thumb-cnt {
    position: absolute; right: 6px; bottom: 5px;
    font-size: 10.5px; font-weight: 700; padding: 2px 6px; border-radius: 999px;
    background: rgba(20, 24, 32, 0.78); color: #fff;
  }
  .mini-img-pill {
    font-size: 10px; font-weight: 600; padding: 1px 5px; border-radius: 999px;
    background: var(--accent-soft); color: var(--accent); border: 1px solid var(--accent-border);
    cursor: pointer; white-space: nowrap;
  }
  .mini-img-pill:hover { background: var(--accent); color: #fff; }
  .media-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 12px; margin-top: 10px;
  }
  .media-card {
    border: 1px solid var(--border); border-radius: 10px; overflow: hidden;
    background: var(--surface-2); cursor: zoom-in; transition: transform 0.12s ease, box-shadow 0.12s ease;
  }
  .media-card:hover { transform: translateY(-2px); box-shadow: var(--shadow); }
  .media-card-img {
    height: 175px; background: var(--surface); display: flex; align-items: center; justify-content: center;
    border-bottom: 1px solid var(--border-soft); overflow: hidden;
  }
  .media-card-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
  .media-card-img.is-svg { background: #ffffff; }
  .media-card-img.is-svg img { object-fit: contain; padding: 8px; }
  .media-card-cap {
    padding: 8px 10px; font-size: 12px; color: var(--ink); font-weight: 600;
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
  }
  .media-kind {
    font-size: 10.5px; font-weight: 600; padding: 1px 6px; border-radius: 999px;
    background: var(--accent-soft); color: var(--accent); border: 1px solid var(--accent-border);
    white-space: nowrap; flex-shrink: 0;
  }
  .md-fig {
    margin: 10px 0; border: 1px solid var(--border); border-radius: 10px; overflow: hidden;
    background: var(--surface-2); cursor: zoom-in;
  }
  .md-fig img { width: 100%; max-height: 360px; object-fit: contain; display: block; background: #fff; }
  .md-fig figcaption { padding: 6px 10px; font-size: 11.8px; color: var(--muted); }
  .lightbox {
    position: fixed; inset: 0; z-index: 95; background: rgba(10, 14, 22, 0.86);
    backdrop-filter: blur(4px); display: none; flex-direction: column;
    align-items: center; justify-content: center; padding: 24px;
  }
  .lightbox.open { display: flex; }
  .lb-stage {
    position: relative; max-width: 92vw; max-height: 78vh; display: flex;
    align-items: center; justify-content: center;
  }
  .lb-stage img {
    max-width: 90vw; max-height: 76vh; border-radius: 10px; background: #ffffff;
    box-shadow: 0 20px 60px rgba(0,0,0,0.55); object-fit: contain;
  }
  .lb-bar {
    margin-top: 14px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
    background: rgba(22, 29, 39, 0.92); color: #f1f5f9; padding: 8px 16px;
    border-radius: 999px; border: 1px solid rgba(255,255,255,0.16); font-size: 13px;
  }
  .lb-bar button {
    background: rgba(255,255,255,0.12); color: #fff; border-color: rgba(255,255,255,0.22);
    padding: 4px 10px; font-size: 12px;
  }
  .lb-bar button:hover { background: rgba(255,255,255,0.24); }
  .canvas-node.dragging, .canvas-node.dragging .note { cursor: grabbing; }
  .note-meta-foot {
    display: flex; align-items: center; gap: 5px; min-width: 0; flex: 1; overflow: hidden;
  }
  .note-time {
    font-size: 11px; color: var(--muted); white-space: nowrap;
  }
  .meta { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 7px; }
  .tag {
    font-size: 10.8px; padding: 2px 6px; border-radius: 6px; color: var(--ink-2);
    background: var(--tag-bg); border: 1px solid var(--tag-border);
  }
  .tag.branch { font-family: ui-monospace, SFMono-Regular, Consolas, monospace; }
  .tag.proj { background: var(--tag-proj-bg); color: var(--tag-proj-ink); border-color: var(--tag-proj-bg); }
  .stages { display: grid; grid-template-columns: repeat(4, 1fr); gap: 4px; margin-bottom: 7px; }
  .stage-pill {
    font-size: 10.5px; text-align: center; padding: 2.5px 2px; border-radius: 6px;
    background: var(--pill-bg); color: var(--pill-ink); border: 1px dashed var(--border);
    cursor: default; user-select: none;
  }
  .stage-pill.done {
    background: var(--pill-done-bg); color: var(--pill-done-ink); border: 1px solid var(--pill-done-border);
    font-weight: 600; cursor: pointer;
  }
  .stage-pill.done:hover { border-color: var(--accent); color: var(--accent); }
  .note-actions {
    display: flex; justify-content: space-between; align-items: center; gap: 6px;
    border-top: 1px dashed var(--border); padding-top: 6px; font-size: 10.8px;
  }
  .note-path {
    color: var(--note-path); font-family: ui-monospace, Consolas, monospace;
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; flex: 1;
  }
  .note-btns { display: flex; gap: 4px; flex-shrink: 0; }
  .note-actions button { padding: 2.5px 7px; font-size: 10.8px; border-radius: 6px; white-space: nowrap; flex-shrink: 0; }
  .note-actions button.approve { background: #e6f4ea; border-color: #8cc99b; color: #1d5a2e; font-weight: 600; }

  /* Quick Inline Sticky Input */
  .quick-sticky { display: flex; gap: 6px; margin-top: auto; padding-top: 6px; }
  .quick-sticky input {
    flex: 1; border: 1px dashed var(--border); background: var(--input-bg); border-radius: 8px;
    padding: 7px 10px; font-size: 12.5px; color: var(--ink);
  }
  .quick-sticky input:focus { outline: 2px solid var(--accent-border); border-style: solid; background: var(--surface); }

  .fold-btn {
    width: 100%; border-style: dashed; background: var(--surface-3); color: var(--muted);
    font-size: 12px; padding: 7px;
  }
  .empty { text-align: center; color: var(--muted); font-size: 12px; padding: 20px 8px; border: 1px dashed var(--border); border-radius: 10px; }

  /* Right Detail Drawer + Timeline */
  .drawer-mask {
    position: fixed; inset: 0; background: rgba(15, 18, 24, 0.45); z-index: 40;
    opacity: 0; pointer-events: none; transition: opacity 0.18s ease;
  }
  .drawer-mask.open { opacity: 1; pointer-events: auto; }
  .drawer {
    position: fixed; top: 0; right: 0; height: 100vh; width: min(700px, 94vw);
    background: var(--surface); border-left: 1px solid var(--border-soft); box-shadow: -12px 0 36px rgba(0,0,0,0.22);
    z-index: 50; transform: translateX(100%); transition: transform 0.2s ease;
    display: flex; flex-direction: column;
  }
  .drawer.open { transform: translateX(0); }
  .drawer-head {
    padding: 15px 20px 11px; border-bottom: 1px solid var(--border-soft); background: var(--surface-2);
    display: flex; justify-content: space-between; align-items: flex-start; gap: 12px;
  }
  .drawer-head h2 { margin: 0 0 6px; font-size: 17px; color: var(--ink); }
  .timeline-bar {
    display: flex; align-items: center; gap: 6px; padding: 9px 20px; background: var(--surface-3);
    border-bottom: 1px solid var(--border-soft); font-size: 11.5px; overflow-x: auto; flex-wrap: nowrap;
  }
  .tl-node {
    display: inline-flex; align-items: center; gap: 4px; padding: 3px 8px; border-radius: 999px;
    background: var(--surface); border: 1px solid var(--border); color: var(--muted); white-space: nowrap;
  }
  .tl-node.hit { border-color: #8cc99b; background: #eef8f0; color: #1d5a2e; font-weight: 600; cursor: pointer; }
  .tl-arrow { color: var(--muted); font-size: 11px; }
  .tl-dur { margin-left: auto; font-family: ui-monospace, Consolas, monospace; color: var(--accent); font-weight: 600; white-space: nowrap; }
  .drawer-tabs {
    display: flex; gap: 6px; padding: 9px 20px; border-bottom: 1px solid var(--border-soft); background: var(--surface); flex-wrap: wrap;
  }
  .dtab {
    font-size: 12.2px; padding: 5px 10px; border-radius: 8px; border: 1px solid var(--border); background: var(--surface-3); color: var(--muted);
  }
  .dtab.has { color: var(--ink); background: var(--surface); }
  .dtab.active { background: var(--accent); color: #fff; border-color: var(--accent); }
  .drawer-body {
    flex: 1; overflow-y: auto; padding: 15px 22px 28px; font-size: 13.5px; line-height: 1.65; color: var(--ink-2);
  }
  .drawer-body h1, .drawer-body h2, .drawer-body h3 { margin: 14px 0 6px; color: var(--ink); }
  .drawer-body h1 { font-size: 17px; border-bottom: 1px solid var(--border-soft); padding-bottom: 4px; }
  .drawer-body h2 { font-size: 15px; }
  .drawer-body h3 { font-size: 14px; }
  .drawer-body pre {
    background: var(--pre-bg); color: var(--pre-ink); padding: 10px 12px; border-radius: 8px;
    overflow-x: auto; font: 12px/1.5 ui-monospace, Consolas, monospace;
  }
  .drawer-body code { background: var(--code-bg); color: var(--ink); padding: 1px 5px; border-radius: 4px; font: 12px ui-monospace, Consolas, monospace; }
  .drawer-body pre code { background: none; padding: 0; color: inherit; }
  .drawer-body blockquote { margin: 8px 0; padding: 6px 12px; border-left: 3px solid var(--accent); background: var(--surface-3); color: var(--ink-2); border-radius: 0 6px 6px 0; }
  .drawer-body ul { padding-left: 20px; margin: 6px 0; }
  .drawer-foot {
    padding: 11px 20px; border-top: 1px solid var(--border-soft); background: var(--surface-2);
    display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap;
  }

  dialog {
    border: 1px solid var(--border); border-radius: 16px; padding: 20px 22px; width: min(520px, 94vw);
    box-shadow: 0 24px 60px rgba(0,0,0,0.28); background: var(--surface); color: var(--ink);
  }
  dialog::backdrop { background: rgba(15, 18, 24, 0.48); backdrop-filter: blur(2px); }
  .field { margin-bottom: 11px; }
  .field label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 4px; }
  .field input, .field textarea, .field select {
    width: 100%; padding: 8px 10px; border: 1px solid var(--border); border-radius: 8px;
    font-size: 13px; font-family: inherit; background: var(--input-bg); color: var(--ink);
  }
  .row2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
  .dlg-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 14px; }

  /* Settings Modal Cards */
  .set-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
  .set-head h3 { margin: 0; font-size: 16px; }
  .set-sec { margin-bottom: 16px; }
  .set-label { font-size: 12px; font-weight: 700; color: var(--muted); margin-bottom: 8px; display: block; }
  .opt-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; }
  .opt-card {
    text-align: left; padding: 10px 11px; border-radius: 11px; border: 1.5px solid var(--border);
    background: var(--surface-2); color: var(--ink); cursor: pointer; display: flex; flex-direction: column; gap: 4px;
    transform: none;
  }
  .opt-card:hover { border-color: var(--accent); background: var(--accent-soft); transform: none; }
  .opt-card.active { border-color: var(--accent); background: var(--accent-soft); box-shadow: 0 0 0 2px var(--accent-border); }
  .opt-title { font-size: 13px; font-weight: 700; display: flex; align-items: center; gap: 5px; }
  .opt-desc { font-size: 11px; color: var(--muted); line-height: 1.38; }
  .swatch-row { display: flex; gap: 4px; margin-top: 3px; }
  .sw { width: 16px; height: 10px; border-radius: 3px; border: 1px solid rgba(0,0,0,0.15); }
  .set-row {
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    padding: 9px 12px; border-radius: 10px; background: var(--surface-2); border: 1px solid var(--border-soft);
    font-size: 12.8px;
  }
  .set-tools { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }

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
    <h1>
      <span id="boardTitle">📌 双 Agent 便签看板</span>
      <span class="sync-badge" id="syncBadge">等待数据</span>
      <button class="mode-chip" id="modeChip" onclick="openSettings()" title="点击切换布局模式或看板风格">🧩 自由白板 · 暖色便签 ▾</button>
      <button class="run-badge" id="runBadge" onclick="toggleRunningFilter()" title="点击只看正在进行的任务"></button>
      <span class="attn-badge" id="attnBadge"></span>
    </h1>
    <p>1 张便签 = 1 条基线分支 = 1 写手 + 1 只读审查 · 按住卡片任意处拖动 · 双击卡片看 01~04 详情 · 快捷键：/ 搜索 · N 新建 · S 设置 · Esc 关闭</p>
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
    <button class="primary" onclick="openModal()">+ 便签</button>
    <button onclick="openSettings()" title="切换自由白板/4列/泳道、主题风格与数据导入导出">⚙️ 设置</button>
    <input id="importFile" type="file" accept=".json" style="display:none" onchange="importJSON(event)" />
  </div>
</header>

<div id="projBar" class="proj-bar"></div>
<main id="board" class="kanban"></main>

<!-- Right Detail Drawer -->
<div id="drawerMask" class="drawer-mask" onclick="closeDrawer()"></div>
<aside id="drawer" class="drawer" aria-hidden="true">
  <div class="drawer-head">
    <div>
      <h2 id="dTitle">任务详情</h2>
      <div class="meta" id="dMeta"></div>
    </div>
    <button onclick="closeDrawer()">✕ 关闭</button>
  </div>
  <div class="timeline-bar" id="dTimeline"></div>
  <div class="drawer-tabs" id="dTabs"></div>
  <div class="drawer-body" id="dBody"></div>
  <div class="drawer-foot">
    <span id="dPath" style="font-family:monospace;font-size:12px;color:var(--muted);"></span>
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
          <option value="主笔 → 只读审查">主笔 → 只读审查</option>
          <option value="Antigravity → Codex(只读)">Antigravity 写 → Codex 审</option>
          <option value="Codex → Antigravity(只读)">Codex 写 → Antigravity 审</option>
        </select>
      </div>
      <div class="field">
        <label>便签颜色 / 优先级</label>
        <select id="fColor">
          <option value="yellow">🟡 常规（黄）</option>
          <option value="pink">🔴 阻塞 / 待我拍板（粉）</option>
          <option value="blue">🔵 调研 / 方案中（蓝）</option>
          <option value="green">🟢 已验证 / 可归档（绿）</option>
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

<dialog id="settingsModal">
  <div class="set-head">
    <h3>⚙️ 看板设置与风格</h3>
    <button type="button" onclick="document.getElementById('settingsModal').close()">✕ 关闭</button>
  </div>

  <div class="set-sec">
    <span class="set-label">布局模式（随时切换，数据完全互通）</span>
    <div class="opt-grid">
      <button type="button" class="opt-card" id="optView-canvas" onclick="setView('canvas')">
        <span class="opt-title">🧩 自由白板</span>
        <span class="opt-desc">点阵画布自由摆放、拖手平移与依赖箭头（默认）</span>
      </button>
      <button type="button" class="opt-card" id="optView-kanban" onclick="setView('kanban')">
        <span class="opt-title">📋 4 列看板</span>
        <span class="opt-desc">待办 / 方案 / 待复核 / 已归档四列拖拽</span>
      </button>
      <button type="button" class="opt-card" id="optView-swimlane" onclick="setView('swimlane')">
        <span class="opt-title">🗂 泳道画框</span>
        <span class="opt-desc">按项目独立画框横排，适合多仓库并行</span>
      </button>
    </div>
  </div>

  <div class="set-sec">
    <span class="set-label">看板视觉风格</span>
    <div class="opt-grid">
      <button type="button" class="opt-card" id="optTheme-warm" onclick="setTheme('warm')">
        <span class="opt-title">📒 暖色便签</span>
        <span class="opt-desc">米白纸质底色 + 经典柔和便签（默认）</span>
        <span class="swatch-row">
          <span class="sw" style="background:#f4f1ea"></span>
          <span class="sw" style="background:#fff3a8"></span>
          <span class="sw" style="background:#d7ecff"></span>
          <span class="sw" style="background:#d8f5d6"></span>
        </span>
      </button>
      <button type="button" class="opt-card" id="optTheme-clean" onclick="setTheme('clean')">
        <span class="opt-title">☀️ 极简白板</span>
        <span class="opt-desc">纯白细点阵 + 白卡彩色左竖条（Miro/Linear）</span>
        <span class="swatch-row">
          <span class="sw" style="background:#ffffff"></span>
          <span class="sw" style="background:#3b82f6"></span>
          <span class="sw" style="background:#10b981"></span>
          <span class="sw" style="background:#eab308"></span>
        </span>
      </button>
      <button type="button" class="opt-card" id="optTheme-dark" onclick="setTheme('dark')">
        <span class="opt-title">🌙 深色护眼</span>
        <span class="opt-desc">深石板画布 + 低饱和暗色便签，夜间友好</span>
        <span class="swatch-row">
          <span class="sw" style="background:#0f141c"></span>
          <span class="sw" style="background:#2e2918"></span>
          <span class="sw" style="background:#18293b"></span>
          <span class="sw" style="background:#162c22"></span>
        </span>
      </button>
    </div>
  </div>

  <div class="set-sec">
    <span class="set-label">同步与数据</span>
    <label class="set-row" style="cursor:pointer;">
      <span>🔄 每 5 秒自动热更新 <code>board_data.js</code></span>
      <input type="checkbox" id="autoSyncChk" checked onchange="setAutoSync(this.checked)" style="width:16px;height:16px;cursor:pointer;" />
    </label>
    <div class="set-tools">
      <button type="button" onclick="exportJSON()">📤 导出 JSON 备份</button>
      <button type="button" onclick="document.getElementById('importFile').click()">📥 导入 JSON</button>
      <button type="button" onclick="autoLayoutCanvas();document.getElementById('settingsModal').close()">✨ 重置白板坐标</button>
    </div>
  </div>
</dialog>

<div id="lightbox" class="lightbox" onclick="if(event.target===this)closeLightbox()">
  <div class="lb-stage">
    <img id="lbImg" src="" alt="" />
  </div>
  <div class="lb-bar">
    <button onclick="stepLightbox(-1)">‹ 上一张</button>
    <span id="lbCaption"></span>
    <span id="lbCount" style="font-family:monospace;opacity:0.8;"></span>
    <button onclick="stepLightbox(1)">下一张 ›</button>
    <button onclick="closeLightbox()">✕ 关闭</button>
  </div>
</div>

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
const NS = location.pathname;
const STORAGE_KEY      = 'dual_agent_sticky_board_v3::' + NS;
const COL_OVERRIDE_KEY = 'dual_agent_sticky_cols_v3::' + NS;
const CANVAS_POS_KEY   = 'dual_agent_canvas_pos_v5::' + NS;
const CANVAS_EDGE_KEY  = 'dual_agent_canvas_edges_v4::' + NS;
const CANVAS_HIDE_KEY  = 'dual_agent_canvas_hide_v4::' + NS;
const VIEW_MODE_KEY    = 'dual_agent_view_mode_v3::' + NS;
const THEME_KEY        = 'dual_agent_theme_v3::' + NS;
const AUTOSYNC_KEY     = 'dual_agent_autosync_v3::' + NS;
const COMPACT_DONE_KEY = 'dual_agent_compact_done_v1::' + NS;
const DONE_VISIBLE_DEFAULT = 3;

const VIEW_LABELS  = { canvas: '🧩 自由白板', kanban: '📋 4列看板', swimlane: '🗂 泳道画框' };
const THEME_LABELS = { warm: '暖色便签', clean: '极简白板', dark: '深色护眼' };

let viewMode = readJson(VIEW_MODE_KEY, 'canvas');
let themeMode = readJson(THEME_KEY, 'warm');
let compactDone = readJson(COMPACT_DONE_KEY, true);
let filterColor = 'all';
let filterProject = 'all';
let filterRunningOnly = false;
let showAllDone = false;
let autoSyncOn = readJson(AUTOSYNC_KEY, true);
let canvasZoom = 1.0;
let linkMode = ''; // '' | 'next' | 'parallel'
let linkSourceId = null;
let selectedIds = new Set();
let spacePanDown = false;
let lastSyncStamp = '';
let knownSignatures = {};
let notes = [];
let activeDrawerId = null;
let activeDrawerTab = null;
let lightboxItems = [];
let lightboxIdx = 0;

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

function readJson(k, fallback) {
  try { const v = JSON.parse(localStorage.getItem(k) || 'null'); return v == null ? fallback : v; } catch { return fallback; }
}

function loadState() {
  const colOverrides = readJson(COL_OVERRIDE_KEY, {});
  const localNotes = readJson(STORAGE_KEY, []);
  window._colOverrides = colOverrides;
  window._canvasPos = readJson(CANVAS_POS_KEY, {});
  window._canvasEdges = readJson(CANVAS_EDGE_KEY, []);
  window._hiddenAutoEdges = readJson(CANVAS_HIDE_KEY, []);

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
      blocked: Boolean(n.blocked) || normColor(n.color) === 'pink',
      running: (n.running === true) || ((colOverrides[id] ? normCol(colOverrides[id]) : normCol(n.col)) === 'discuss' && n.running !== false),
      progress: String(n.progress || n.current_step || '').trim(),
      branch: n.branch || '',
      roles: normRoles(n.roles),
      desc: n.desc || n.summary || '',
      files,
      docs: n.docs || {},
      doc_times: n.doc_times || {},
      images: Array.isArray(n.images) ? n.images : [],
      task_dir_uri: n.task_dir_uri || '',
      depends_on: Array.isArray(n.depends_on) ? n.depends_on : (n.depends_on ? [n.depends_on] : []),
      related: Array.isArray(n.related) ? n.related : (n.related ? [n.related] : []),
      links: Array.isArray(n.links) ? n.links : [],
      updated_at: n.updated_at || ''
    };
  });

  const autoKeys = new Set(autoNotes.map(n => n.project + '::' + n.slug));
  notes = [...autoNotes, ...localNotes.filter(n => !n.auto && !autoKeys.has((n.project || '') + '::' + n.slug))];

  if (window.BOARD_PROJECT) {
    document.title = `双 Agent 便签看板 · ${window.BOARD_PROJECT}`;
    document.getElementById('boardTitle').textContent = `📌 双 Agent 便签看板 · ${window.BOARD_PROJECT}`;
  }
  document.getElementById('syncBadge').textContent =
    window.BOARD_SYNCED_AT ? `已同步 ${window.BOARD_SYNCED_AT.slice(5)}` : '已加载';

  const runCnt = notes.filter(n => n.running && n.col !== 'done').length;
  const runEl = document.getElementById('runBadge');
  if (runCnt > 0) {
    runEl.innerHTML = `<i class="live-dot"></i>${runCnt} 项干活中${filterRunningOnly ? '（仅看）' : ''}`;
    runEl.classList.add('show');
    runEl.classList.toggle('active', filterRunningOnly);
  } else {
    filterRunningOnly = false;
    runEl.classList.remove('show', 'active');
  }

  const needAttn = notes.filter(n => n.blocked || n.col === 'review').length;
  const attnEl = document.getElementById('attnBadge');
  if (needAttn > 0) {
    attnEl.textContent = `🙋 ${needAttn} 项待我介入/复核`;
    attnEl.classList.add('show');
  } else {
    attnEl.classList.remove('show');
  }
}

function persist() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(notes.filter(n => !n.auto)));
  localStorage.setItem(COL_OVERRIDE_KEY, JSON.stringify(window._colOverrides || {}));
  localStorage.setItem(CANVAS_POS_KEY, JSON.stringify(window._canvasPos || {}));
  localStorage.setItem(CANVAS_EDGE_KEY, JSON.stringify(window._canvasEdges || []));
  localStorage.setItem(CANVAS_HIDE_KEY, JSON.stringify(window._hiddenAutoEdges || []));
}

function toast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  setTimeout(() => el.classList.remove('show'), 2200);
}

function updateSettingsUI() {
  for (const v of ['canvas', 'kanban', 'swimlane']) {
    const el = document.getElementById('optView-' + v);
    if (el) el.classList.toggle('active', viewMode === v);
  }
  for (const t of ['warm', 'clean', 'dark']) {
    const el = document.getElementById('optTheme-' + t);
    if (el) el.classList.toggle('active', themeMode === t);
  }
  const chk = document.getElementById('autoSyncChk');
  if (chk) chk.checked = Boolean(autoSyncOn);
  const chip = document.getElementById('modeChip');
  if (chip) chip.textContent = `${VIEW_LABELS[viewMode] || '🧩 自由白板'} · ${THEME_LABELS[themeMode] || '暖色便签'} ▾`;
}

function openSettings() {
  updateSettingsUI();
  document.getElementById('settingsModal').showModal();
}

function setView(mode, save = true) {
  viewMode = ['kanban', 'swimlane', 'canvas'].includes(mode) ? mode : 'canvas';
  if (save) localStorage.setItem(VIEW_MODE_KEY, JSON.stringify(viewMode));
  linkMode = ''; linkSourceId = null;
  updateSettingsUI();
  render();
}

function setTheme(theme, save = true) {
  themeMode = ['warm', 'clean', 'dark'].includes(theme) ? theme : 'warm';
  document.body.dataset.theme = themeMode;
  if (save) localStorage.setItem(THEME_KEY, JSON.stringify(themeMode));
  updateSettingsUI();
}

function setAutoSync(on) {
  autoSyncOn = Boolean(on);
  localStorage.setItem(AUTOSYNC_KEY, JSON.stringify(autoSyncOn));
  toast(autoSyncOn ? '已开启 5 秒自动热更新' : '已暂停自动热更新');
}

function toggleRunningFilter() {
  filterRunningOnly = !filterRunningOnly;
  const runEl = document.getElementById('runBadge');
  if (runEl) {
    const runCnt = notes.filter(n => n.running && n.col !== 'done').length;
    runEl.innerHTML = `<i class="live-dot"></i>${runCnt} 项干活中${filterRunningOnly ? '（仅看）' : ''}`;
    runEl.classList.toggle('active', filterRunningOnly);
  }
  render();
}

function getFilteredNotes() {
  const kw = document.getElementById('searchInput').value.trim().toLowerCase();
  return notes.filter(n => {
    if (filterRunningOnly && !(n.running && n.col !== 'done')) return false;
    if (filterProject !== 'all' && n.project !== filterProject) return false;
    if (filterColor !== 'all' && normColor(n.color) !== filterColor) return false;
    if (kw && !(n.title + ' ' + n.branch + ' ' + n.desc + ' ' + n.progress + ' ' + n.slug + ' ' + n.project).toLowerCase().includes(kw)) return false;
    return true;
  });
}

function renderProjectBar() {
  const bar = document.getElementById('projBar');
  const projects = [...new Set(notes.map(n => n.project).filter(Boolean))];
  if (projects.length <= 1 || viewMode === 'swimlane') { bar.classList.remove('show'); return; }
  bar.classList.add('show');
  bar.innerHTML = `<span style="font-size:12px;color:var(--muted);">项目筛选：</span>` +
    ['all', ...projects].map(p => {
      const cnt = p === 'all' ? notes.length : notes.filter(n => n.project === p).length;
      const active = filterProject === p ? 'active' : '';
      return `<button class="proj-pill ${active}" onclick="setProject('${escapeAttr(p)}')">${p === 'all' ? '全部项目' : escapeHtml(p)} (${cnt})</button>`;
    }).join('');
}
function setProject(p) { filterProject = p; render(); }

function formatSummaryHtml(text) {
  return escapeHtml(text || '').replace(/(^|\n)(结论|成果|进展|状态|卡点|注意|待测|下一步)(：|:)/g, '$1<strong>$2：</strong>');
}

function buildCard(n, opts = {}) {
  const { multiProj = false, changed = false, compact = false, canvas = false } = opts;
  const isLive = Boolean(n.running && n.col !== 'done');
  const isCompactDone = Boolean(canvas && compactDone && n.col === 'done' && !n.blocked);
  const card = document.createElement('article');
  card.className = `note ${normColor(n.color)}${isLive ? ' is-running' : ''}${isCompactDone ? ' compact-done' : ''}${changed ? ' flash' : ''}`;
  if (!canvas) {
    card.draggable = true;
    card.ondragstart = e => e.dataTransfer.setData('text/plain', n.id);
  }

  let badgeHtml = '';
  if (n.blocked || normColor(n.color) === 'pink') {
    badgeHtml = `<span class="intervene-pill">🙋 待我拍板</span>`;
  } else if (isLive) {
    badgeHtml = `<span class="live-pill"><i class="live-dot"></i>干活中</span>`;
  } else if (n.col === 'review') {
    badgeHtml = `<span class="intervene-pill review">👀 待复核</span>`;
  } else if (isCompactDone) {
    badgeHtml = `<span class="mini-done-mark" title="已完成归档（双击看细节）">✅</span>`;
  } else if (canvas) {
    const colLabel = { todo: '📝 待办', discuss: '💬 推进中', done: '✅ 已完成' }[n.col] || '📝 待办';
    badgeHtml = `<span class="status-pill${n.col === 'done' ? ' done' : ''}">${colLabel}</span>`;
  }

  const stageHtml = STAGES.map(st => {
    const has = (n.files && n.files.includes(st.file)) || (n.docs && n.docs[st.file]);
    const cls = has ? 'stage-pill done' : 'stage-pill';
    const click = has ? `onclick="event.stopPropagation();openDrawer('${escapeAttr(n.id)}','${st.file}')"` : '';
    return `<span class="${cls}" ${click} title="${st.label}">${has ? '✓' : '○'} ${st.short}</span>`;
  }).join('');

  const shortTime = n.updated_at ? n.updated_at.replace('T', ' ').slice(5, 16) : '';
  const approveBtn = n.col === 'review'
    ? `<button class="approve" onclick="event.stopPropagation();copyApprove('${escapeAttr(n.id)}')" title="复制放行指令">放行</button>` : '';
  card.ondblclick = e => {
    if (e.target.closest('button') || e.target.closest('.stage-pill')) return;
    e.stopPropagation();
    openDrawer(n.id);
  };
  if (isCompactDone) {
    const oneLine = String(n.desc || '').replace(/\n+/g, ' ');
    const imgCount = (n.images || []).length;
    const imgBadge = imgCount
      ? `<span class="mini-img-pill" onclick="event.stopPropagation();openDrawer('${escapeAttr(n.id)}','media')" title="查看 ${imgCount} 张架构/结果图">🖼 ${imgCount}</span>` : '';
    card.innerHTML = `
      <div class="note-head">
        <div class="note-title">${escapeHtml(n.title)}</div>
        ${badgeHtml}
      </div>
      ${oneLine ? `<div class="note-desc" title="按住拖动，双击查看完整详情">${formatSummaryHtml(oneLine)}</div>` : ''}
      <div class="note-actions">
        <div class="note-meta-foot">
          ${multiProj && n.project ? `<span class="tag proj">${escapeHtml(n.project)}</span>` : ''}
          ${shortTime ? `<span class="note-time">${escapeHtml(shortTime)}</span>` : ''}
          ${imgBadge}
        </div>
        <span class="note-time" style="opacity:0.75;">双击看细节</span>
      </div>
    `;
    return card;
  }
  const imgs = n.images || [];
  let thumbHtml = '';
  if (imgs.length) {
    const first = imgs[0];
    const isSvg = /\.svg(\?|$)/i.test(first.src || '');
    const kindIcon = first.kind === 'arch' ? '📐 ' : '📊 ';
    thumbHtml = `
      <div class="note-thumb${isSvg ? ' is-svg' : ''}" onclick="event.stopPropagation();openNoteLightbox('${escapeAttr(n.id)}',0)" title="点击放大查看高清图">
        <img src="${escapeAttr(first.src)}" alt="${escapeAttr(first.caption || '')}" loading="lazy" />
        <span class="note-thumb-cap">${kindIcon}${escapeHtml(first.caption || '关键图表')}</span>
        ${imgs.length > 1 ? `<span class="note-thumb-cnt">+${imgs.length}</span>` : ''}
      </div>`;
  }
  card.innerHTML = `
    <div class="note-head">
      <div class="note-title">${escapeHtml(n.title)}</div>
      ${badgeHtml}
    </div>
    ${isLive && n.progress ? `<div class="live-step" title="${escapeAttr(n.progress)}"><i class="live-dot"></i><span>${escapeHtml(n.progress)}</span></div>` : ''}
    ${thumbHtml}
    ${n.desc ? `<div class="note-desc" title="按住拖动位置，双击查看完整技术细节">${formatSummaryHtml(n.desc)}</div>` : ''}
    ${compact ? '' : `<div class="stages">${stageHtml}</div>`}
    <div class="note-actions">
      <div class="note-meta-foot">
        ${multiProj && n.project ? `<span class="tag proj">${escapeHtml(n.project)}</span>` : ''}
        ${shortTime ? `<span class="note-time">${escapeHtml(shortTime)}</span>` : ''}
      </div>
      <div class="note-btns">
        <button onclick="event.stopPropagation();openDrawer('${escapeAttr(n.id)}')">看细节</button>
        ${approveBtn}
        <button onclick="event.stopPropagation();copyCmd('${escapeAttr(n.id)}')" title="复制接棒指令">接棒</button>
        ${n.auto ? '' : `<button onclick="event.stopPropagation();openModal('${escapeAttr(n.id)}')">改</button><button onclick="event.stopPropagation();delNote('${escapeAttr(n.id)}')">删</button>`}
      </div>
    </div>
  `;
  return card;
}

function quickAddSticky(title, project = '', x = null, y = null) {
  const t = String(title || '').trim();
  if (!t) return;
  const id = 'n' + Date.now();
  const slug = new Date().toISOString().slice(0,10).replace(/-/g,'') + '-quick-' + String(Date.now()).slice(-4);
  const item = {
    id, auto: false, project: project || window.BOARD_PROJECT || '',
    title: t, slug, branch: '', roles: '主笔 → 只读审查',
    color: 'yellow', blocked: false, col: 'todo', desc: '随手速记便签（点击「接棒」交给 Agent 自动落盘）',
    files: [], docs: {}, doc_times: {},
    updated_at: new Date().toISOString().slice(0,16).replace('T',' ')
  };
  notes.unshift(item);
  if (x != null && y != null) (window._canvasPos = window._canvasPos || {})[id] = { x, y };
  persist();
  render(new Set([id]));
  toast('已秒贴黄色便签');
}

function renderKanban(board, visible, changedIds) {
  board.className = 'kanban';
  const kw = document.getElementById('searchInput').value.trim();
  const multiProj = new Set(notes.map(n => n.project).filter(Boolean)).size > 1;
  for (const col of COLS) {
    const colEl = document.createElement('section');
    colEl.className = 'col';
    colEl.dataset.col = col.id;
    colEl.ondragover = e => { e.preventDefault(); colEl.classList.add('drag-over'); };
    colEl.ondragleave = () => colEl.classList.remove('drag-over');
    colEl.ondrop = e => {
      e.preventDefault(); colEl.classList.remove('drag-over');
      const id = e.dataTransfer.getData('text/plain');
      const n = notes.find(x => x.id === id);
      if (n) {
        n.col = col.id;
        if (n.auto) (window._colOverrides = window._colOverrides || {})[n.id] = col.id;
        persist(); render();
      }
    };
    const items = visible.filter(n => n.col === col.id);
    colEl.innerHTML = `<div class="col-head"><span>${col.title}</span><span class="count">${items.length}</span></div>`;
    if (!items.length) {
      colEl.innerHTML += `<div class="empty">暂无便签</div>`;
    } else {
      const limit = (col.id === 'done' && !showAllDone && !kw) ? DONE_VISIBLE_DEFAULT : items.length;
      for (const n of items.slice(0, limit)) {
        colEl.appendChild(buildCard(n, { multiProj, changed: changedIds.has(n.id) }));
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
    if (col.id === 'todo') {
      const qs = document.createElement('div');
      qs.className = 'quick-sticky';
      qs.innerHTML = `<input type="text" placeholder="+ 打一句想法按 Enter 秒贴便签..." />`;
      const inp = qs.querySelector('input');
      inp.onkeydown = e => {
        if (e.key === 'Enter' && inp.value.trim()) {
          quickAddSticky(inp.value, filterProject === 'all' ? '' : filterProject);
        }
      };
      colEl.appendChild(qs);
    }
    board.appendChild(colEl);
  }
}

function renderSwimlanes(board, visible, changedIds) {
  board.className = 'swimlane';
  const projects = [...new Set(visible.map(n => n.project || '默认项目'))];
  if (!projects.length) {
    board.innerHTML = `<div class="empty">当前筛选条件下暂无便签</div>`;
    return;
  }
  for (const proj of projects) {
    const pItems = visible.filter(n => (n.project || '默认项目') === proj);
    const frame = document.createElement('section');
    frame.className = 'frame-box';
    const attn = pItems.filter(n => n.blocked || n.col === 'review').length;
    frame.innerHTML = `
      <div class="frame-head">
        <div class="frame-title">
          <span class="tag proj" style="font-size:12px;padding:3px 9px;">${escapeHtml(proj)}</span>
          <span style="font-size:12px;color:var(--muted);">共 ${pItems.length} 项任务${attn ? ` · <strong style="color:#e11d48;">${attn} 项待介入</strong>` : ''}</span>
        </div>
        <button onclick="openModal('', '${escapeAttr(proj)}')">+ 给该项目贴便签</button>
      </div>`;
    const grid = document.createElement('div');
    grid.className = 'frame-grid';
    for (const col of COLS) {
      const cBox = document.createElement('div');
      cBox.className = 'frame-col';
      cBox.ondragover = e => { e.preventDefault(); cBox.style.outline = '2px dashed #2c5f8a'; };
      cBox.ondragleave = () => { cBox.style.outline = 'none'; };
      cBox.ondrop = e => {
        e.preventDefault(); cBox.style.outline = 'none';
        const id = e.dataTransfer.getData('text/plain');
        const n = notes.find(x => x.id === id);
        if (n) {
          n.col = col.id;
          if (n.auto) (window._colOverrides = window._colOverrides || {})[n.id] = col.id;
          persist(); render();
        }
      };
      const items = pItems.filter(n => n.col === col.id);
      cBox.innerHTML = `<div class="frame-col-head"><span>${col.title}</span><span>${items.length}</span></div>`;
      if (!items.length) {
        cBox.innerHTML += `<div style="font-size:11px;color:var(--muted);text-align:center;padding:12px 0;">空</div>`;
      } else {
        for (const n of items) cBox.appendChild(buildCard(n, { multiProj: false, changed: changedIds.has(n.id) }));
      }
      grid.appendChild(cBox);
    }
    frame.appendChild(grid);
    board.appendChild(frame);
  }
}

function resolveTaskId(ref, currentProj, allNotes) {
  if (!ref) return null;
  const s = String(ref).trim();
  const exact = allNotes.find(x => x.id === s);
  if (exact) return exact.id;
  const sameProj = allNotes.find(x => x.slug === s && (!currentProj || x.project === currentProj));
  if (sameProj) return sameProj.id;
  const anySlug = allNotes.find(x => x.slug === s);
  return anySlug ? anySlug.id : null;
}

function getAllEdges(visible) {
  const visIds = new Set(visible.map(n => n.id));
  const hidden = new Set(window._hiddenAutoEdges || []);
  const out = [];
  const seen = new Set();

  const pushEdge = (from, to, type, auto, manualIdx = -1) => {
    if (!from || !to || from === to || !visIds.has(from) || !visIds.has(to)) return;
    const key = type === 'parallel'
      ? `parallel::${[from, to].sort().join('<>')}`
      : `next::${from}->${to}`;
    if (seen.has(key)) return;
    if (auto && hidden.has(key)) return;
    seen.add(key);
    out.push({ from, to, type, auto, key, manualIdx });
  };

  for (const n of visible) {
    for (const dep of (n.depends_on || [])) {
      pushEdge(resolveTaskId(dep, n.project, visible), n.id, 'next', true);
    }
    for (const rel of (n.related || [])) {
      pushEdge(n.id, resolveTaskId(rel, n.project, visible), 'parallel', true);
    }
    for (const lk of (n.links || [])) {
      const target = resolveTaskId(lk.to || lk.target, n.project, visible);
      const t = (lk.type === 'parallel' || lk.type === 'related') ? 'parallel' : 'next';
      if (t === 'next') pushEdge(n.id, target, 'next', true);
      else pushEdge(n.id, target, 'parallel', true);
    }
  }
  (window._canvasEdges || []).forEach((ed, idx) => {
    pushEdge(ed.from, ed.to, ed.type === 'parallel' ? 'parallel' : 'next', false, idx);
  });
  return out;
}

function isCardCompact(n) {
  return Boolean(compactDone && n.col === 'done' && !n.blocked);
}

function toggleCompactDone() {
  compactDone = !compactDone;
  localStorage.setItem(COMPACT_DONE_KEY, JSON.stringify(compactDone));
  window._canvasPos = {};
  persist();
  render();
  toast(compactDone ? '已完成任务已缩小，聚焦正在做的任务' : '已展开全部已完成便签');
}

function computeGraphLayout(visible) {
  const pos = window._canvasPos || {};
  const allEdges = getAllEdges(visible);
  const byId = new Map(visible.map(n => [n.id, n]));

  // Group into undirected connected components across projects so active chains rise to the top!
  const adj = new Map(visible.map(n => [n.id, new Set()]));
  for (const e of allEdges) {
    if (adj.has(e.from) && adj.has(e.to)) {
      adj.get(e.from).add(e.to);
      adj.get(e.to).add(e.from);
    }
  }
  const visited = new Set();
  const components = [];
  for (const n of visible) {
    if (visited.has(n.id)) continue;
    const comp = [];
    const q = [n.id];
    visited.add(n.id);
    while (q.length) {
      const cur = q.shift();
      comp.push(byId.get(cur));
      for (const nb of (adj.get(cur) || [])) {
        if (!visited.has(nb)) { visited.add(nb); q.push(nb); }
      }
    }
    const hasRunning = comp.some(x => x.running && x.col !== 'done');
    const hasActive = comp.some(x => x.col !== 'done' || x.blocked);
    const latest = comp.map(x => String(x.updated_at || '')).sort().pop() || '';
    components.push({ comp, hasRunning, hasActive, latest });
  }

  // Sort: live running chains FIRST -> review/todo chains -> archived historical chains (newest first)
  components.sort((a, b) => {
    if (a.hasRunning !== b.hasRunning) return a.hasRunning ? -1 : 1;
    if (a.hasActive !== b.hasActive) return a.hasActive ? -1 : 1;
    return b.latest.localeCompare(a.latest);
  });

  let baseY = 26;
  for (const { comp } of components) {
    const idSet = new Set(comp.map(n => n.id));
    const nextEdges = allEdges.filter(e => e.type === 'next' && idSet.has(e.from) && idSet.has(e.to));

    const layer = {};
    const parents = {};
    for (const n of comp) { layer[n.id] = 0; parents[n.id] = []; }
    for (const e of nextEdges) parents[e.to].push(e.from);
    for (let iter = 0; iter < comp.length; iter++) {
      let changed = false;
      for (const e of nextEdges) {
        if (layer[e.from] + 1 > layer[e.to]) {
          layer[e.to] = layer[e.from] + 1;
          changed = true;
        }
      }
      if (!changed) break;
    }

    const maxLayer = Math.max(0, ...comp.map(n => layer[n.id]));
    const cols = [];
    const rowIndex = {};
    let maxRows = 1;
    for (let lv = 0; lv <= maxLayer; lv++) {
      const colNodes = comp.filter(n => layer[n.id] === lv);
      colNodes.sort((a, b) => {
        const pa = parents[a.id].map(id => rowIndex[id]).filter(Number.isFinite);
        const pb = parents[b.id].map(id => rowIndex[id]).filter(Number.isFinite);
        const ba = pa.length ? pa.reduce((s, v) => s + v, 0) / pa.length : 999;
        const bb = pb.length ? pb.reduce((s, v) => s + v, 0) / pb.length : 999;
        if (ba !== bb) return ba - bb;
        return String(a.updated_at || '').localeCompare(String(b.updated_at || ''));
      });
      colNodes.forEach((n, r) => { rowIndex[n.id] = r; });
      cols.push(colNodes);
      if (colNodes.length > maxRows) maxRows = colNodes.length;
    }

    // Dynamic per-column width & per-row height (compact done cards take much less room!)
    const colX = [];
    let curX = 36;
    for (let lv = 0; lv <= maxLayer; lv++) {
      colX.push(curX);
      const anyFull = cols[lv].some(n => !isCardCompact(n));
      curX += anyFull ? 360 : 254;
    }
    const rowY = [];
    let curY = baseY;
    for (let r = 0; r < maxRows; r++) {
      rowY.push(curY);
      const anyTall = cols.some(c => c[r] && !isCardCompact(c[r]) && (c[r].images || []).length > 0);
      const anyFull = cols.some(c => c[r] && !isCardCompact(c[r]));
      curY += anyTall ? 375 : (anyFull ? 275 : 146);
    }

    for (let lv = 0; lv <= maxLayer; lv++) {
      cols[lv].forEach((n, r) => {
        if (!pos[n.id]) pos[n.id] = { x: colX[lv], y: rowY[r] };
      });
    }
    baseY = curY + 34;
  }
  window._canvasPos = pos;
  return pos;
}

function autoLayoutCanvas() {
  window._canvasPos = {};
  window._hiddenAutoEdges = [];
  persist();
  render();
  fitCanvasToView();
  toast('已按任务前后与并列关系自动排成图');
}

function fitCanvasToView() {
  const vp = document.getElementById('canvasVp');
  const visible = getFilteredNotes();
  const pos = window._canvasPos || {};
  if (!vp || !visible.length) return;
  let maxX = 400, maxY = 300;
  for (const n of visible) {
    const p = pos[n.id];
    if (!p) continue;
    maxX = Math.max(maxX, p.x + 330);
    maxY = Math.max(maxY, p.y + 275);
  }
  const zx = (vp.clientWidth - 36) / maxX;
  const zy = (vp.clientHeight - 36) / maxY;
  const nextZ = Math.min(1.0, Math.max(0.45, Math.floor(Math.min(zx, zy) * 20) / 20));
  if (Math.abs(nextZ - canvasZoom) >= 0.02) {
    canvasZoom = nextZ;
    render();
  }
}

function renderCanvas(board, visible, changedIds) {
  board.className = 'canvas-wrap';
  const pos = computeGraphLayout(visible);
  const edges = getAllEdges(visible);
  const multiProj = new Set(notes.map(n => n.project).filter(Boolean)).size > 1;

  let maxX = 2200, maxY = 1350;
  for (const n of visible) {
    const p = pos[n.id];
    if (p) { maxX = Math.max(maxX, p.x + 520); maxY = Math.max(maxY, p.y + 420); }
  }

  board.innerHTML = `
    <div class="canvas-controls">
      <button class="${linkMode === 'next' ? 'link-active' : ''}" onclick="toggleLinkMode('next')" title="点两张卡片连出前后演进箭头">${linkMode === 'next' ? '🔗 点两张卡连前后…' : '🔗 前后连线 →'}</button>
      <button class="${linkMode === 'parallel' ? 'link-active' : ''}" onclick="toggleLinkMode('parallel')" title="点两张卡片连出并列关联虚线">${linkMode === 'parallel' ? '⬌ 点两张卡连并列…' : '⬌ 并列连线 ┄'}</button>
      <button onclick="zoomCanvas(-0.1)">－</button>
      <span style="font-size:12px;font-family:monospace;min-width:40px;text-align:center;">${Math.round(canvasZoom * 100)}%</span>
      <button onclick="zoomCanvas(0.1)">＋</button>
      <button onclick="fitCanvasToView()" title="缩放以一屏看完整个关系图">适配全图</button>
      <button onclick="autoLayoutCanvas()" title="按前后关系从左到右自动排成图，正在干的置顶">🗺 按关系成图</button>
      <button class="${compactDone ? 'link-active' : ''}" onclick="toggleCompactDone()" title="已完成任务缩小为精简卡，突出正在进行中的任务">${compactDone ? '📦 已完成精简' : '📖 展开已完成'}</button>
      <span id="selPill" class="sel-pill"></span>
      <span class="edge-legend"><span><i class="solid"></i>前后演进</span><span><i class="dashed"></i>并列关联</span></span>
      <span class="canvas-hint">空白拖框多选 · 拖选中卡一起移 · 右键/空格拖画布 · 双击看详情</span>
    </div>
    <div class="canvas-viewport${spacePanDown ? ' space-pan' : ''}" id="canvasVp">
      <div class="canvas-stage" id="canvasStage" style="width:${maxX}px;height:${maxY}px;transform:scale(${canvasZoom});">
        <div class="select-box" id="selectBox"></div>
        <svg class="canvas-svg" id="canvasSvg" width="${maxX}" height="${maxY}">
          <defs>
            <marker id="arrowHead" markerWidth="10" markerHeight="8" refX="8.5" refY="4" orient="auto">
              <polygon class="canvas-arrow" points="0 0.5, 9.5 4, 0 7.5"></polygon>
            </marker>
            <marker id="dotMark" markerWidth="7" markerHeight="7" refX="3.5" refY="3.5" orient="auto">
              <circle class="canvas-dot" cx="3.5" cy="3.5" r="2.6"></circle>
            </marker>
          </defs>
        </svg>
      </div>
    </div>`;

  const vp = document.getElementById('canvasVp');
  const stage = document.getElementById('canvasStage');
  const svg = document.getElementById('canvasSvg');
  const selBox = document.getElementById('selectBox');
  const selPill = document.getElementById('selPill');
  const nodeEls = {};
  let suppressCtxMenu = false;

  const visIdSet = new Set(visible.map(n => n.id));
  for (const id of [...selectedIds]) { if (!visIdSet.has(id)) selectedIds.delete(id); }

  function syncSelectionUI() {
    for (const [id, el] of Object.entries(nodeEls)) {
      el.classList.toggle('selected', selectedIds.has(id));
    }
    if (selPill) {
      if (selectedIds.size > 0) {
        selPill.textContent = `已选 ${selectedIds.size} 张 · 拖任意选中卡一起移动`;
        selPill.classList.add('show');
      } else {
        selPill.classList.remove('show');
      }
    }
  }

  vp.oncontextmenu = e => {
    if (suppressCtxMenu) { e.preventDefault(); suppressCtxMenu = false; }
  };

  vp.ondblclick = e => {
    if (e.target !== stage && e.target !== vp) return;
    const rect = stage.getBoundingClientRect();
    const x = Math.max(20, Math.round((e.clientX - rect.left) / canvasZoom - 140));
    const y = Math.max(20, Math.round((e.clientY - rect.top) / canvasZoom - 40));
    const title = prompt('在白板此处秒贴一张便签（输入任务标题）：');
    if (title && title.trim()) quickAddSticky(title, '', x, y);
  };

  // Left-drag empty canvas = Windows marquee multi-select; Right/Middle/Space+Left drag = hand pan
  vp.onmousedown = e => {
    if (e.target !== stage && e.target !== vp && e.target !== svg) return;
    const wantPan = (e.button === 1) || (e.button === 2) || (e.button === 0 && spacePanDown);
    if (wantPan) {
      e.preventDefault();
      vp.classList.add('panning');
      const sx = e.clientX, sy = e.clientY, sl = vp.scrollLeft, st = vp.scrollTop;
      let panned = false;
      const onMove = ev => {
        if (!panned && (Math.abs(ev.clientX - sx) > 3 || Math.abs(ev.clientY - sy) > 3)) panned = true;
        vp.scrollLeft = sl - (ev.clientX - sx);
        vp.scrollTop = st - (ev.clientY - sy);
      };
      const onUp = () => {
        if (e.button === 2 && panned) suppressCtxMenu = true;
        vp.classList.remove('panning');
        window.removeEventListener('mousemove', onMove);
        window.removeEventListener('mouseup', onUp);
      };
      window.addEventListener('mousemove', onMove);
      window.addEventListener('mouseup', onUp);
      return;
    }
    if (e.button !== 0) return;
    e.preventDefault();
    const rect = stage.getBoundingClientRect();
    const sx = (e.clientX - rect.left) / canvasZoom;
    const sy = (e.clientY - rect.top) / canvasZoom;
    const additive = e.ctrlKey || e.shiftKey;
    const baseSel = additive ? new Set(selectedIds) : new Set();
    if (!additive) { selectedIds.clear(); syncSelectionUI(); }
    let draggingBox = false;

    const onMove = ev => {
      const r = stage.getBoundingClientRect();
      const cx = (ev.clientX - r.left) / canvasZoom;
      const cy = (ev.clientY - r.top) / canvasZoom;
      if (!draggingBox && Math.abs(cx - sx) < 4 && Math.abs(cy - sy) < 4) return;
      draggingBox = true;
      const x1 = Math.min(sx, cx), y1 = Math.min(sy, cy);
      const x2 = Math.max(sx, cx), y2 = Math.max(sy, cy);
      selBox.style.display = 'block';
      selBox.style.left = x1 + 'px';
      selBox.style.top = y1 + 'px';
      selBox.style.width = (x2 - x1) + 'px';
      selBox.style.height = (y2 - y1) + 'px';

      const nextSel = new Set(baseSel);
      for (const n of visible) {
        const p = pos[n.id], el = nodeEls[n.id];
        if (!p || !el) continue;
        const nw = el.offsetWidth || 208, nh = el.offsetHeight || 110;
        if (p.x < x2 && p.x + nw > x1 && p.y < y2 && p.y + nh > y1) {
          nextSel.add(n.id);
        }
      }
      selectedIds = nextSel;
      syncSelectionUI();
    };
    const onUp = () => {
      selBox.style.display = 'none';
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
      if (draggingBox && selectedIds.size > 1) {
        toast(`已框选 ${selectedIds.size} 张便签，按住任意一张可一起拖动`);
      }
    };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
  };
  vp.onwheel = e => {
    if (!e.ctrlKey) return;
    e.preventDefault();
    zoomCanvas(e.deltaY < 0 ? 0.1 : -0.1);
  };

  function computeEdgePath(aPos, aEl, bPos, bEl) {
    const aw = (aEl && aEl.offsetWidth) || 285, ah = (aEl && aEl.offsetHeight) || 205;
    const bw = (bEl && bEl.offsetWidth) || 285, bh = (bEl && bEl.offsetHeight) || 205;
    const acx = aPos.x + aw / 2, acy = aPos.y + ah / 2;
    const bcx = bPos.x + bw / 2, bcy = bPos.y + bh / 2;
    const dx = bcx - acx, dy = bcy - acy;

    let x1, y1, x2, y2, c1x, c1y, c2x, c2y;
    if (Math.abs(dx) >= Math.abs(dy) * 0.72) {
      if (dx >= 0) {
        x1 = aPos.x + aw; y1 = acy; x2 = bPos.x; y2 = bcy;
      } else {
        x1 = aPos.x; y1 = acy; x2 = bPos.x + bw; y2 = bcy;
      }
      const bend = Math.max(48, Math.abs(x2 - x1) * 0.45);
      const dir = dx >= 0 ? 1 : -1;
      c1x = x1 + dir * bend; c1y = y1; c2x = x2 - dir * bend; c2y = y2;
    } else {
      if (dy >= 0) {
        x1 = acx; y1 = aPos.y + ah; x2 = bcx; y2 = bPos.y;
      } else {
        x1 = acx; y1 = aPos.y; x2 = bcx; y2 = bPos.y + bh;
      }
      const bend = Math.max(42, Math.abs(y2 - y1) * 0.45);
      const dir = dy >= 0 ? 1 : -1;
      c1x = x1; c1y = y1 + dir * bend; c2x = x2; c2y = y2 - dir * bend;
    }
    return `M ${x1} ${y1} C ${c1x} ${c1y}, ${c2x} ${c2y}, ${x2} ${y2}`;
  }

  function drawEdges() {
    svg.querySelectorAll('.canvas-edge').forEach(el => el.remove());
    const curEdges = getAllEdges(visible);
    curEdges.forEach(ed => {
      const a = pos[ed.from], b = pos[ed.to];
      if (!a || !b) return;
      const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      path.setAttribute('class', `canvas-edge ${ed.type}`);
      if (ed.type === 'parallel') {
        path.setAttribute('marker-start', 'url(#dotMark)');
        path.setAttribute('marker-end', 'url(#dotMark)');
      } else {
        path.setAttribute('marker-end', 'url(#arrowHead)');
      }
      path.setAttribute('d', computeEdgePath(a, nodeEls[ed.from], b, nodeEls[ed.to]));
      const titleEl = document.createElementNS('http://www.w3.org/2000/svg', 'title');
      titleEl.textContent = (ed.type === 'parallel' ? '并列关联关系' : '前后演进关系') + '（点击可删除/隐藏）';
      path.appendChild(titleEl);
      path.onclick = () => {
        if (ed.auto) {
          window._hiddenAutoEdges = [...new Set([...(window._hiddenAutoEdges || []), ed.key])];
          persist(); drawEdges(); toast('已隐藏该关系连线（点「按关系成图」可恢复）');
        } else if (ed.manualIdx >= 0) {
          window._canvasEdges.splice(ed.manualIdx, 1);
          persist(); drawEdges(); toast('已删除连线');
        }
      };
      svg.appendChild(path);
    });
  }

  for (const n of visible) {
    const wrap = document.createElement('div');
    const isLive = Boolean(n.running && n.col !== 'done');
    wrap.className = `canvas-node${isCardCompact(n) ? ' is-compact' : ''}${isLive ? ' is-live-node' : ''}${selectedIds.has(n.id) ? ' selected' : ''}${linkSourceId === n.id ? ' linking-src' : ''}`;
    wrap.style.left = pos[n.id].x + 'px';
    wrap.style.top = pos[n.id].y + 'px';
    const card = buildCard(n, { multiProj, changed: changedIds.has(n.id), canvas: true });
    wrap.appendChild(card);
    nodeEls[n.id] = wrap;

    wrap.onmousedown = e => {
      if (e.button !== 0) return;
      if (e.target.closest('button') || e.target.closest('.stage-pill') || e.target.closest('.note-thumb') || e.target.closest('.mini-img-pill')) return;
      if (linkMode) {
        e.preventDefault();
        if (!linkSourceId) {
          linkSourceId = n.id; render();
          toast(linkMode === 'parallel' ? '已选第一张卡，再点并列关联卡' : '已选前置卡，再点后续演进卡');
        } else if (linkSourceId !== n.id) {
          window._canvasEdges = window._canvasEdges || [];
          window._canvasEdges.push({ from: linkSourceId, to: n.id, type: linkMode });
          const label = linkMode === 'parallel' ? '并列虚线' : '前后箭头';
          linkSourceId = null; linkMode = ''; persist(); render(); toast(`已创建${label}`);
        }
        return;
      }
      e.preventDefault();
      if (e.ctrlKey || e.shiftKey) {
        if (selectedIds.has(n.id)) selectedIds.delete(n.id); else selectedIds.add(n.id);
        syncSelectionUI();
        if (!selectedIds.has(n.id)) return;
      } else if (!selectedIds.has(n.id)) {
        if (selectedIds.size > 0) { selectedIds.clear(); syncSelectionUI(); }
      }

      const dragIds = selectedIds.has(n.id)
        ? [...selectedIds].filter(id => pos[id] && nodeEls[id])
        : [n.id];
      const origins = {};
      let minOrigX = Infinity, minOrigY = Infinity;
      for (const id of dragIds) {
        origins[id] = { x: pos[id].x, y: pos[id].y };
        if (pos[id].x < minOrigX) minOrigX = pos[id].x;
        if (pos[id].y < minOrigY) minOrigY = pos[id].y;
      }

      const startX = e.clientX, startY = e.clientY;
      let moved = false;
      for (const id of dragIds) {
        nodeEls[id].style.zIndex = 14;
        nodeEls[id].classList.add('dragging');
      }
      const onMove = ev => {
        if (!moved && Math.abs(ev.clientX - startX) < 3 && Math.abs(ev.clientY - startY) < 3) return;
        moved = true;
        const dx = Math.max(10 - minOrigX, Math.round((ev.clientX - startX) / canvasZoom));
        const dy = Math.max(14 - minOrigY, Math.round((ev.clientY - startY) / canvasZoom));
        for (const id of dragIds) {
          pos[id].x = origins[id].x + dx;
          pos[id].y = origins[id].y + dy;
          nodeEls[id].style.left = pos[id].x + 'px';
          nodeEls[id].style.top = pos[id].y + 'px';
        }
        drawEdges();
      };
      const onUp = () => {
        for (const id of dragIds) {
          nodeEls[id].style.zIndex = nodeEls[id].classList.contains('is-live-node') ? 8 : 5;
          nodeEls[id].classList.remove('dragging');
        }
        window.removeEventListener('mousemove', onMove);
        window.removeEventListener('mouseup', onUp);
        if (moved) persist();
      };
      window.addEventListener('mousemove', onMove);
      window.addEventListener('mouseup', onUp);
    };
    stage.appendChild(wrap);
  }
  syncSelectionUI();
  drawEdges();
}

function toggleLinkMode(type = 'next') {
  linkMode = (linkMode === type) ? '' : type;
  linkSourceId = null;
  render();
}
function zoomCanvas(delta) {
  canvasZoom = Math.min(1.4, Math.max(0.45, Math.round((canvasZoom + delta) * 100) / 100));
  render();
}

function render(changedIds = new Set()) {
  renderProjectBar();
  const visible = getFilteredNotes();
  const board = document.getElementById('board');
  board.innerHTML = '';
  if (viewMode === 'swimlane') renderSwimlanes(board, visible, changedIds);
  else if (viewMode === 'canvas') renderCanvas(board, visible, changedIds);
  else renderKanban(board, visible, changedIds);
}

function resolveImgSrc(raw, baseUri) {
  const s = String(raw || '').trim();
  if (!s) return '';
  if (/^(https?:|file:|data:)/i.test(s)) return s;
  if (/^[a-zA-Z]:[\\/]/.test(s)) return 'file:///' + s.replace(/\\/g, '/');
  if (baseUri) return baseUri.replace(/\/+$/, '') + '/' + s.replace(/^\.?\//, '');
  return s;
}

function openLightboxList(items, idx = 0) {
  if (!items || !items.length) return;
  lightboxItems = items;
  lightboxIdx = Math.max(0, Math.min(idx, items.length - 1));
  renderLightbox();
  document.getElementById('lightbox').classList.add('open');
}
function openNoteLightbox(noteId, idx = 0) {
  const n = notes.find(x => x.id === noteId);
  if (!n || !(n.images || []).length) return;
  openLightboxList(n.images, idx);
}
function openSingleLightbox(src, caption = '') {
  openLightboxList([{ src, caption }], 0);
}
function renderLightbox() {
  const item = lightboxItems[lightboxIdx];
  if (!item) return;
  document.getElementById('lbImg').src = item.src;
  document.getElementById('lbCaption').textContent = item.caption || '图表预览';
  document.getElementById('lbCount').textContent = `${lightboxIdx + 1} / ${lightboxItems.length}`;
}
function stepLightbox(delta) {
  if (lightboxItems.length <= 1) return;
  lightboxIdx = (lightboxIdx + delta + lightboxItems.length) % lightboxItems.length;
  renderLightbox();
}
function closeLightbox() {
  document.getElementById('lightbox').classList.remove('open');
}

/* Lightweight offline Markdown renderer (supports inline images) */
function renderMarkdown(md, baseUri = '') {
  if (!md) return '<p style="color:var(--muted);">该阶段文档尚未落盘。</p>';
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
      html += line.trim(); continue;
    }
    const imgM = line.trim().match(/^!\[([^\]]*)\]\(([^)]+)\)$/);
    if (imgM) {
      if (inUl) { html += '</ul>'; inUl = false; }
      const alt = imgM[1] || '图表';
      const url = resolveImgSrc(imgM[2], baseUri);
      html += `<figure class="md-fig" onclick="openSingleLightbox('${escapeAttr(url)}','${escapeAttr(alt)}')"><img src="${escapeAttr(url)}" alt="${escapeAttr(alt)}" /><figcaption>🖼 ${alt}（点击放大）</figcaption></figure>`;
      continue;
    }
    let s = line.replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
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

function formatSpan(times) {
  const vals = Object.values(times || {}).map(s => Date.parse(String(s).replace(' ', 'T'))).filter(Number.isFinite);
  if (vals.length < 2) return '';
  const mins = Math.max(0, Math.round((Math.max(...vals) - Math.min(...vals)) / 60000));
  return mins >= 60 ? `总跨度 ${Math.floor(mins/60)}h ${mins%60}m` : `总跨度 ${mins}m`;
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

  // Mira-style 4-stage timestamp audit timeline
  const tl = document.getElementById('dTimeline');
  const nodes = STAGES.map(st => {
    const t = (n.doc_times || {})[st.file];
    const has = Boolean((n.docs || {})[st.file]);
    const shortT = t ? String(t).slice(11, 16) : '--:--';
    const click = has ? `onclick="switchDrawerTab('${st.file}')"` : '';
    return `<span class="tl-node${has ? ' hit' : ''}" ${click}>${has ? '●' : '○'} ${st.short} ${shortT}</span>`;
  }).join('<span class="tl-arrow">→</span>');
  const spanText = formatSpan(n.doc_times);
  tl.innerHTML = nodes + (spanText ? `<span class="tl-dur">⏱ ${spanText}</span>` : '');

  const avail = STAGES.filter(st => n.docs && n.docs[st.file]);
  activeDrawerTab = preferredFile || (avail.length ? avail[avail.length - 1].file : 'summary');
  drawDrawerTab(n);

  document.getElementById('drawerMask').classList.add('open');
  document.getElementById('drawer').classList.add('open');
}

function buildMediaGalleryHtml(n) {
  const imgs = n.images || [];
  if (!imgs.length) return '<p style="color:var(--muted);">暂无架构图或关键结果图。可将 .svg / .png / .jpg 放入该任务的 assets/ 目录后自动展示。</p>';
  return `<div class="media-grid">` + imgs.map((im, idx) => {
    const isSvg = /\.svg(\?|$)/i.test(im.src || '');
    const kindLabel = im.kind === 'arch' ? '📐 架构图' : '📊 结果图';
    return `<div class="media-card" onclick="openNoteLightbox('${escapeAttr(n.id)}',${idx})">
      <div class="media-card-img${isSvg ? ' is-svg' : ''}"><img src="${escapeAttr(im.src)}" alt="${escapeAttr(im.caption || '')}" /></div>
      <div class="media-card-cap"><span>${escapeHtml(im.caption || '图表 ' + (idx + 1))}</span><span class="media-kind">${kindLabel}</span></div>
    </div>`;
  }).join('') + `</div>`;
}

function drawDrawerTab(n) {
  const tabsEl = document.getElementById('dTabs');
  const imgs = n.images || [];
  const allTabs = [
    { file: 'summary', label: '摘要总览' },
    ...(imgs.length ? [{ file: 'media', label: `🖼 图表与架构 (${imgs.length})` }] : []),
    ...STAGES
  ];
  tabsEl.innerHTML = allTabs.map(t => {
    const has = t.file === 'summary' || t.file === 'media' || Boolean(n.docs && n.docs[t.file]);
    const cls = `dtab${has ? ' has' : ''}${activeDrawerTab === t.file ? ' active' : ''}`;
    const tick = (t.file !== 'summary' && t.file !== 'media' && has) ? ' ✓' : '';
    return `<button class="${cls}" onclick="switchDrawerTab('${t.file}')">${t.label}${tick}</button>`;
  }).join('');

  const body = document.getElementById('dBody');
  if (activeDrawerTab === 'summary') {
    body.innerHTML = `<h2>任务摘要</h2><p style="white-space:pre-wrap;">${formatSummaryHtml(n.desc || '暂无摘要')}</p>` +
      (imgs.length ? `<h2>关键图表与架构</h2>${buildMediaGalleryHtml(n)}` : '');
  } else if (activeDrawerTab === 'media') {
    body.innerHTML = `<h2>架构图与关键结果图（点击任意图全屏放大）</h2>${buildMediaGalleryHtml(n)}`;
  } else {
    body.innerHTML = renderMarkdown((n.docs || {})[activeDrawerTab] || '', n.task_dir_uri || '');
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

function openModal(id = '', defaultProject = '') {
  const modal = document.getElementById('noteModal');
  const n = notes.find(x => x.id === id);
  window._modalProject = defaultProject || (n ? n.project : (window.BOARD_PROJECT || ''));
  document.getElementById('modalTitle').textContent = n ? '编辑便签' : '新建便签';
  document.getElementById('fId').value = n ? n.id : '';
  document.getElementById('fTitle').value = n ? n.title : '';
  document.getElementById('fSlug').value = n ? n.slug : new Date().toISOString().slice(0,10).replace(/-/g,'') + '-';
  document.getElementById('fBranch').value = n ? n.branch : '';
  document.getElementById('fRoles').value = n ? n.roles : '主笔 → 只读审查';
  document.getElementById('fColor').value = n ? normColor(n.color) : 'yellow';
  document.getElementById('fCol').value = n ? n.col : 'todo';
  document.getElementById('fDesc').value = n ? n.desc : '';
  modal.showModal();
}

function saveNote(e) {
  e.preventDefault();
  const id = document.getElementById('fId').value || ('n' + Date.now());
  const color = document.getElementById('fColor').value;
  const data = {
    id, auto: false, project: window._modalProject || window.BOARD_PROJECT || '',
    title: document.getElementById('fTitle').value.trim(),
    slug: document.getElementById('fSlug').value.trim() || id,
    branch: document.getElementById('fBranch').value.trim(),
    roles: document.getElementById('fRoles').value,
    color, blocked: color === 'pink',
    col: document.getElementById('fCol').value,
    desc: document.getElementById('fDesc').value.trim(),
    files: [], docs: {}, doc_times: {},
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
  const blob = new Blob([JSON.stringify({ notes, canvasPos: window._canvasPos, canvasEdges: window._canvasEdges }, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob); a.download = 'tasks.json'; a.click();
}
function importJSON(e) {
  const f = e.target.files[0]; if (!f) return;
  const r = new FileReader();
  r.onload = () => {
    try {
      const parsed = JSON.parse(r.result);
      if (Array.isArray(parsed)) notes = parsed;
      else if (parsed && Array.isArray(parsed.notes)) {
        notes = parsed.notes;
        if (parsed.canvasPos) window._canvasPos = parsed.canvasPos;
        if (parsed.canvasEdges) window._canvasEdges = parsed.canvasEdges;
      }
      persist(); render(); toast('已导入便签与白板布局');
    } catch { toast('JSON 格式无效'); }
  };
  r.readAsText(f);
}

function snapshotSigs() {
  const map = {};
  for (const n of notes) map[n.id] = `${n.col}|${n.running}|${n.progress}|${n.updated_at}|${n.desc}|${(n.files||[]).join(',')}|${(n.images||[]).length}`;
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
    lastSyncStamp = stamp; knownSignatures = curr;
    if (!document.getElementById('noteModal').open && !document.getElementById('settingsModal').open) {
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
  const lbOpen = document.getElementById('lightbox').classList.contains('open');
  if (lbOpen) {
    if (e.key === 'Escape') { closeLightbox(); return; }
    if (e.key === 'ArrowLeft') { stepLightbox(-1); return; }
    if (e.key === 'ArrowRight') { stepLightbox(1); return; }
  }
  if (e.key === 'Escape') {
    closeDrawer(); linkMode = ''; linkSourceId = null; selectedIds.clear();
    if (document.getElementById('noteModal').open) document.getElementById('noteModal').close();
    if (document.getElementById('settingsModal').open) document.getElementById('settingsModal').close();
    render();
  }
  if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
  if (e.code === 'Space' && viewMode === 'canvas') {
    e.preventDefault();
    spacePanDown = true;
    const vp = document.getElementById('canvasVp');
    if (vp) vp.classList.add('space-pan');
  }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'a' && viewMode === 'canvas') {
    e.preventDefault();
    selectedIds = new Set(getFilteredNotes().map(n => n.id));
    render();
    toast(`已全选 ${selectedIds.size} 张便签`);
  }
  if (e.key === '/') { e.preventDefault(); document.getElementById('searchInput').focus(); }
  if (e.key.toLowerCase() === 'n') { e.preventDefault(); openModal(); }
  if (e.key.toLowerCase() === 's') { e.preventDefault(); openSettings(); }
});
document.addEventListener('keyup', e => {
  if (e.code === 'Space') {
    spacePanDown = false;
    const vp = document.getElementById('canvasVp');
    if (vp) vp.classList.remove('space-pan');
  }
});

loadState();
lastSyncStamp = String(window.BOARD_SYNCED_AT || '');
knownSignatures = snapshotSigs();
// Support optional URL hash e.g. #view=swimlane&theme=dark&settings=1&fit=1&open=0
const hashParams = new URLSearchParams(location.hash.replace(/^#/, ''));
setTheme(hashParams.get('theme') || themeMode, !hashParams.get('theme'));
setView(hashParams.get('view') || viewMode, !hashParams.get('view'));
if (hashParams.get('fit') === '1') setTimeout(fitCanvasToView, 60);
if (hashParams.get('settings') === '1') openSettings();
if (hashParams.has('open') && notes.length) {
  const idx = Number(hashParams.get('open')) || 0;
  if (notes[idx]) openDrawer(notes[idx].id, hashParams.get('tab') || null);
}
if (hashParams.has('lightbox') && notes.length) {
  const idx = Number(hashParams.get('lightbox')) || 0;
  if (notes[idx] && (notes[idx].images || []).length) openNoteLightbox(notes[idx].id, 0);
}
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


def collect_images(task_dir: Path, meta: dict) -> list[dict]:
    items = []
    seen = set()

    def infer_kind(name: str, cap: str, explicit: str = "") -> str:
        if explicit in ("arch", "result"):
            return explicit
        low = (name + " " + cap).lower()
        if any(k in low for k in ("arch", "flow", "pipeline", "dag", "架构", "流程", "拓扑")) or name.lower().endswith(".svg"):
            return "arch"
        return "result"

    def add_path(fp: Path, caption: str = "", kind: str = ""):
        if not fp.exists() or not fp.is_file() or fp.suffix.lower() not in IMG_EXTS:
            return
        rp = fp.resolve()
        if rp in seen:
            return
        seen.add(rp)
        cap = caption.strip() or fp.stem.replace("_", " ").replace("-", " ")
        items.append({
            "src": rp.as_uri(),
            "caption": cap,
            "kind": infer_kind(fp.name, cap, kind),
        })

    for entry in (meta.get("images") or []):
        if isinstance(entry, str):
            raw, cap, kind = entry, "", ""
        elif isinstance(entry, dict):
            raw = str(entry.get("src") or entry.get("path") or "")
            cap = str(entry.get("caption") or entry.get("title") or "")
            kind = str(entry.get("kind") or "")
        else:
            continue
        if not raw:
            continue
        if raw.startswith(("http://", "https://", "file://", "data:")):
            items.append({"src": raw, "caption": cap or "图表", "kind": infer_kind(raw, cap, kind)})
        else:
            p = Path(raw)
            add_path(p if p.is_absolute() else (task_dir / p), cap, kind)

    for sub in (task_dir, task_dir / "assets", task_dir / "images"):
        if sub.exists() and sub.is_dir():
            for fp in sorted(sub.iterdir()):
                add_path(fp)
    return items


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
        status_str = str(meta.get("status", "")).lower()
        if "running" in meta:
            running = bool(meta.get("running")) and col != "done"
        else:
            running = (col == "discuss" or status_str in ("running", "active", "in_progress")) and col != "done"
        progress = str(meta.get("progress") or meta.get("current_step") or "").strip()
        color = meta.get("color") or (
            "green" if col == "done" else ("yellow" if running else ("blue" if col == "discuss" else "yellow"))
        )
        docs = {}
        doc_times = {}
        files = []
        for fname in DOC_FILES:
            fp = d / fname
            if fp.exists():
                files.append(fname)
                docs[fname] = read_doc(fp)
                doc_times[fname] = datetime.fromtimestamp(fp.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
        images = collect_images(d, meta)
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
            "blocked": bool(meta.get("blocked", False)),
            "running": running,
            "progress": progress,
            "branch": meta.get("branch", ""),
            "roles": meta.get("roles", "主笔 → 只读审查"),
            "desc": summary,
            "summary": summary,
            "files": files,
            "docs": docs,
            "doc_times": doc_times,
            "images": images,
            "task_dir_uri": d.resolve().as_uri(),
            "depends_on": meta.get("depends_on") or [],
            "related": meta.get("related") or [],
            "links": meta.get("links") or [],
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


def sync_unified_hub(current_root: Path):
    if current_root.name == "ai-tasks-hub":
        return
    candidates = [
        Path.home() / ".gemini" / "config" / "skills" / "dual-agent-workbench" / "scripts" / "sync_all_boards.py",
        Path(__file__).resolve().parent / "sync_all_boards.py",
    ]
    for script in candidates:
        if script.exists():
            try:
                subprocess.run([sys.executable, str(script)], check=False, timeout=8,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
            return


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=ROOT, help="Target .ai-tasks directory")
    ap.add_argument("--force-html", action="store_true", help="Overwrite existing board.html")
    ap.add_argument("--no-hub", action="store_true", help="Skip refreshing unified ai-tasks-hub board")
    args = ap.parse_args()

    root = args.root.resolve()
    project = root.parent.name if root.name == ".ai-tasks" else root.name
    notes = collect_notes(root, project=project)
    out, board_html = emit_board(root, notes, project, force_html=args.force_html)
    print(f"Synced {len(notes)} task(s) -> {out} (board.html ready: {board_html})")
    if not args.no_hub:
        sync_unified_hub(root)


if __name__ == "__main__":
    main()
