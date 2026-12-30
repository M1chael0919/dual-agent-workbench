#!/usr/bin/env python3
"""Aggregate .ai-tasks/ across multiple projects into one unified multi-project board."""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_board import collect_notes, emit_board


DEFAULT_SCAN_ROOTS = [
    Path.home() / "Desktop",
    Path.home() / "Documents" / "ChatGPT",
    Path.home() / ".gemini" / "antigravity" / "scratch",
]


def discover_ai_tasks(scan_roots: list[Path], max_depth: int = 3) -> list[Path]:
    found = []
    seen = set()
    for base in scan_roots:
        if not base.exists():
            continue
        base_depth = len(base.parts)
        for cur, dirs, _ in os.walk(base):
            p = Path(cur)
            if p.name == ".ai-tasks":
                rp = p.resolve()
                if rp not in seen:
                    seen.add(rp)
                    found.append(rp)
                dirs[:] = []
                continue
            if len(p.parts) - base_depth >= max_depth:
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if d == ".ai-tasks" or not d.startswith(".") and d not in ("node_modules", ".git", "__pycache__", "toolchains", "build")]
    return sorted(found)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=Path.home() / ".gemini" / "antigravity" / "scratch" / "ai-tasks-hub",
                    help="Output directory for unified multi-project board.html")
    ap.add_argument("--scan", type=Path, action="append", help="Additional root directory to scan")
    ap.add_argument("--force-html", action="store_true", help="Overwrite existing board.html")
    args = ap.parse_args()

    roots = list(DEFAULT_SCAN_ROOTS) + (args.scan or [])
    task_dirs = discover_ai_tasks(roots)
    all_notes = []
    for td in task_dirs:
        proj = td.parent.name
        all_notes.extend(collect_notes(td, project=proj))

    all_notes.sort(key=lambda x: str(x.get("updated_at", "")), reverse=True)
    out, board_html = emit_board(args.out.resolve(), all_notes, "全局多项目总看板", force_html=args.force_html)
    print(f"Aggregated {len(all_notes)} task(s) from {len(task_dirs)} project(s) -> {board_html}")


if __name__ == "__main__":
    main()
