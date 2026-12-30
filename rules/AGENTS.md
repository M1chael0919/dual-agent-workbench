## Default Engineering Workflow (Auto-Trigger)

- For any coding, bugfix, architecture/design, board/GPU deployment, cross-agent review, or Git commit/push task, **load and follow the `dual-agent-workbench` skill by default**.
- Enforce: 1 task = 1 baseline branch = 1 writer + 1 read-only reviewer; shared state in `.ai-tasks/<slug>/` (zero human copy-paste); phase-relay fresh sessions before ~50% context; clean Git hygiene (never include `codex` in branch names, never push without confirmation); post-deploy runtime verification; write `.ai-tasks/<slug>/meta.json` board notes in **Chinese** and auto-sync `board_data.js` / `board.html`.
- Pure Q&A, quick command lookups, or read-only explanations skip `.ai-tasks/` creation.
