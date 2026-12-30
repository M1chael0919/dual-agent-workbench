# Dual-Agent Workbench Skill

一个面向双智能体（Antigravity / Gemini + OpenAI Codex CLI）协作工程的极简个人 Skill，提炼自真实机器人、感知、嵌入式与多仓库工程会话。

## 核心设计

- **单一事实基线（1 Task = 1 Baseline = 1 Writer + 1 Read-Only Reviewer）**：避免并发修改冲突与人工在多窗口间复制粘贴，统一通过 `.ai-tasks/<slug>/` 交接状态，并在阶段切换或上下文接近 ~50% 时采用接力新会话。
- **双模型偏差对冲（Dual-Model Bias Countermeasures）**：
  - 约束 Codex 的过度设计、过度严苛后置拦截与吞掉子进程 `stderr`；
  - 约束 Gemini 的过度乐观与真机部署盲区（强制读只读 Diff Review + 目标板 ELF / SHA-256 / 进程映射 / NPU 实测验收）。
- **AI/策略集成通用铁律**：明示下游真实执行能力边界、隔离真实执行账本与模型自写笔记/废样本、绝不靠调 Prompt 迁就有缺陷的本地门控、新增后置拦截前必测正例误杀率。
- **原生接口优先**：自建桥接或封装前，先查原生头文件、导出符号（`nm -D`）与既有配置开关。
- **Skill 瘦身守恒（Skill Hygiene）**：全局主文件严格去项目化、锁定单文件 **≤ 85 行**；单项目细节留在对应仓库的 `AGENTS.md` / `docs/`，跨 ≥2 个项目复现才提纯升格并合并淘汰旧条文。

## 目录结构

```text
dual-agent-workbench/
├── README.md
└── skills/
    └── dual-agent-workbench/
        └── SKILL.md
```

## 安装与同步

将 `skills/dual-agent-workbench/SKILL.md` 复制到全局 Skill 目录即可生效：

- **Windows (PowerShell)**：
  ```powershell
  New-Item -ItemType Directory -Force "$env:USERPROFILE\.gemini\config\skills\dual-agent-workbench" | Out-Null
  Copy-Item ".\skills\dual-agent-workbench\SKILL.md" "$env:USERPROFILE\.gemini\config\skills\dual-agent-workbench\SKILL.md" -Force
  ```
- **Linux / macOS**：
  ```bash
  mkdir -p ~/.gemini/config/skills/dual-agent-workbench
  cp skills/dual-agent-workbench/SKILL.md ~/.gemini/config/skills/dual-agent-workbench/SKILL.md
  ```
