---
name: dual-agent-workbench
description: >-
  Personalized single-baseline, dual-agent (Antigravity + Codex CLI) engineering
  workflow for Michael's robotics, perception, RKNN/NPU, and multi-repo field
  projects. Mined from 380 Codex threads (5,393 turns, Jul–Dec 2026) and major
  Antigravity sessions. Enforces 1 task = 1 baseline = 1 writer + 1 read-only
  reviewer via .ai-tasks/<slug>/, eliminates human copy-paste, enforces Git/push
  hygiene, curbs Codex over-engineering, and corrects Gemini over-optimism.
---

# Dual-Agent Workbench (Michael's Full-History Personalized Skill)

Distilled from **380 Codex threads (5,393 turns, 2026-07-02 → 2026-12-29)** + **4 major Antigravity sessions** across `touch to goal`, `rgbandmid360`, `rknn_eye_v2`, `MM-NAV`, `bpx`, `v2`, `a2newcamera`, `vla`, `led-playback-repair`, `robonix`, `LinkTrack`, and `UWB`.

## 1. Non-Negotiable Iron Laws
1. **One Task = One Baseline = One Writer (with Phase-Relay Sessions)**:
   - Only ONE agent edits code on ONE git branch at any time.
   - The second agent runs strictly in `-Sandbox read-only` mode (via `codex-supervisor`'s `run_codex.ps1`) to review plans and `git diff`.
   - Never spin up two concurrent writers on two worktrees for the same module.
   - **Treat chat sessions as disposable relays, not permanent state**: persist state in `.ai-tasks/<slug>/`, keep **at most 1 active session per sticky note at a time**, and start a fresh session (archiving the previous one) whenever switching phases (e.g., investigation/plan -> implementation/deploy) or before context fills past ~50% (to prevent context-compaction intelligence drop — 349 compactions observed historically). Route quick ad-hoc lookups to a single scratch session instead of spawning 1-turn orphan threads in project workspaces.
2. **Zero Human Copy-Paste**:
   - NEVER ask Michael to copy prompts, markdown plans, or review outputs between Antigravity and Codex (653 historical turns were wasted on cross-agent handoff!).
   - All shared artifacts live in `.ai-tasks/<YYYYMMDD-slug>/` (**write all `01~04` markdown docs in Chinese**, keeping exact technical identifiers/paths/hashes):
     - `01_context.md` (P0 goal, live logs/config snapshot, explicit non-goals, human actions during test)
     - `02_plan.md` (first-principles + native-SDK check, <=3 files per micro-step, verification & rollback)
     - `03_review.md` (read-only cross-review output, hard cap: **2 rounds max**)
     - `04_delivery.md` (tests, ELF/NPU/service verification, backup path, commit/branch); save architecture `.svg` diagrams or key result `.png/.jpg` plots in `.ai-tasks/<slug>/assets/` (and optional `images` in `meta.json`) for board preview.
3. **Git & Push Hygiene (Hard Personal Preference)**:
   - Always commit with Michael's identity (`user.name=M1chael0919`, `user.email=2956011381@qq.com`).
   - **NEVER put `codex` in branch names** (use clean descriptive names like `feat/patrol-field-YYYYMMDD` or `fix/<issue>`).
   - **NEVER modify other branches** or push to remote (especially Gitee / upstream main) without explicit approval; commit locally first when user asks for review before push.

## 2. Dual-Model Bias Countermeasures (Empirical Calibration)

### Curbing Codex's Failure Modes (Over-Engineering / Over-Strict Guards / State-Machine Regressions)
- **Observed across `MM-NAV`, `rknn_eye_v2` (13.3% interrupt rate), `led-playback-repair`, `2.5Drebuild`**:
  - Stacks defensive patches (`observedBodyColumn`, `patrol_detour`, `body_relative_z`) or deadlock-prone safety locks (`led-playback-repair`).
  - Edits timing/state transitions in media/following loops (`rknn_eye_v2`) without verifying baseline playback/lock semantics, causing regressions & rollbacks.
  - Defaults to heavy ML/2.5D/multi-step software workarounds when a native SDK command, geometry method, or 1-line ownership lock exists.
- **Countermeasure**:
  - Every Codex prompt MUST include a **Complexity Budget** (`MaxFiles <= 3`, explicit `Non-Goals`, "prefer native SDK/hardware API or config over new software layers").
  - Classify every Codex review finding into `P0_REAL_BUG`, `RUNTIME_GAP`, or `OVER_ENGINEERING`, and explicitly waive `OVER_ENGINEERING`.
  - For any AI/policy integration: state downstream execution capabilities explicitly in context, isolate verified execution ledgers from model notes/unexecuted frames, never swallow subprocess `stderr`, never tune prompts to accommodate a broken local guard, and measure positive-sample false-rejection rates before adding post-hoc checks.

### Curbing Gemini / Antigravity's Failure Modes (Over-Optimism / Runtime Blind Spots)
- **Observed across `MM-NAV`, `MMS-Fusion`, `.51` deploys**:
  - Simplifies fast and can miss subtle safety/control edge cases (e.g., `R03` flat-ground Z in stair bands, `R04` `continue` skipping `pos = pos_next`).
  - Assumes restarting the main service reloads everything, missing child-process stale `.so` (`inspection-supervisor`), site config overrides (`waypoints.json` `max_speed: 0.35`), or Windows PowerShell quoting / CRLF patch issues.
- **Countermeasure**:
  - Before closing any safety/control/localization/state-machine change, run **1 mandatory read-only Codex Diff Review** focused on edge cases, thread races, and silent config overrides.
  - After any embedded/board deploy (RK3588 / A733 / 4090), ALWAYS verify:
    1. Binary arch (`readelf -h` `AArch64`) + `sha256sum` match on target;
    2. Restart ALL parent supervisors and verify `stale_count=0` in `/proc/*/maps`;
    3. Verify live site configs (YAML/JSON) won't silently override the new behavior;
    4. For RKNN/NPU/VLM tasks, verify real NPU core utilization & FPS (not just CPU fallback or 1 core at 50% while other 2 cores sit at 0%).

## 3. Prompting Guardrails (Amplify Strengths & Intercept Traps)

### Always Run Michael's 3 Signature First-Principles Checks Before Coding
1. **Can we delete a layer?** (e.g., direct trajectory to SCAN instead of extra LightNav hop; 2D BEV/360 instead of 2.5D rebuild; classical geometry/LiDAR instead of low-precision NN).
2. **Does the hardware / SDK already have a native interface?** Inspect native headers / exported binary symbols (`nm -D`) and existing config switches before building any custom bridge or wrapper.
3. **Respect `"先审不改"` / `"暂时不用上传/部署"` gates strictly** — never jump ahead to editing or deploying.

### Auto-Intercept 3 Common Prompt Traps
1. **Trap: `"全都修完 + 根除 + 顺便... + 直接部署"`** (68 historical instances):
   - Split into **P0** (1–3 files, immediate root cause) and park "顺便/另外" items as the next sticky note in `.ai-tasks/board.html`.
2. **Trap: Multi-axis request in one turn** (algorithm + FPS + multi-dog concurrency + video streaming + real robot):
   - Lock to **single-unit happy path first** (1 dog / 1 offline clip / 1 core verified), defer scaling to P1.
3. **Trap: Symptom-only report without test context** (e.g., screenshot + "怎么又..." without noting manual teleop, reboot, or map switch):
   - Pull full timestamped hardware logs first AND explicitly check whether manual teleop, restart, or config/map switch happened in that window.

## 4. Standard 4-Step Execution Loop
1. **Evidence (`01_context.md`)**: Pull real logs/configs from target hardware (`.51` / `4090` / RK3588); record branch baseline, non-goals, and any manual test actions.
2. **Plan + First-Principles (`02_plan.md`)**: Propose minimal fix; check native SDK/config alternatives before writing code.
3. **Cross-Review (`03_review.md`)**: Run Codex CLI (`run_codex.ps1 -Sandbox read-only`) against `01_context.md` + `02_plan.md` (or `git diff`). Hard cap: **2 rounds**. Adjudicate `P0_REAL_BUG` vs `OVER_ENGINEERING`.
4. **Start-First Board Registration, Verify & Auto-Sync (`04_delivery.md` + `meta.json`)**: **BEFORE reading code/logs or editing** on any non-Q&A task, FIRST create `.ai-tasks/<slug>/meta.json` (`col: "discuss"`, `color: "yellow"`, `running: true`, `progress: "正在..."`, plain-Chinese `title`/`summary` with `结论：` / `成果：` / `状态：` — strictly NO English, commit hashes, version numbers, branch names, or file paths on the card face) and run `python3 .ai-tasks/sync_board.py` (copy from `scripts/sync_board.py` if missing; auto-refreshes both project board and `ai-tasks-hub`). Refresh `progress` at each phase (context/plan/review/delivery); edit on the single baseline branch -> offline test -> verify ELF/SHA-256/NPU/services/`stale_count=0` -> commit locally with `M1chael0919` (no `codex` in branch name) -> push only on confirmation; set `running: false`, `col: "review"` until approved (`"done"` after archive). **Single-Tip Chain Rule**: at most ONE tip card per task chain stays `running`/`review` — whenever starting a follow-up task, set `depends_on: [<prev_slug>]` (or `related` for parallel work) and immediately archive the superseded predecessor (`col: "done"`, `color: "green"`, `running: false`), then sync again.

> **Skill Hygiene**: Keep this global file strictly project-agnostic and **<= 85 lines** (single file); keep project-specific lessons in each repo's `AGENTS.md` / `docs/`, and promote a rule here only after it recurs across >=2 projects (merge/prune older lines on every update).
