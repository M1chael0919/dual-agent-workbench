# Dual-Agent Workbench (Multi-IDE Skill & Plugin)

一个面向双智能体（Antigravity / Gemini + OpenAI Codex CLI）协作工程的**单一正文来源（Single Source of Truth）**跨 IDE 插件与 Skill 仓库，提炼自真实机器人、感知、嵌入式与多仓库工程会话。

所有平台共用同一份 79 行核心文档 [skills/dual-agent-workbench/SKILL.md](skills/dual-agent-workbench/SKILL.md)，其余目录均为极薄的规范清单与入口映射（零正文重复）。

## 核心设计

- **单一事实基线（1 Task = 1 Baseline = 1 Writer + 1 Read-Only Reviewer）**：避免并发修改冲突与跨窗口人工复制粘贴，统一通过 `.ai-tasks/<slug>/` 交接状态，并在阶段切换或上下文接近 ~50% 时采用接力新会话。
- **双模型偏差对冲（Dual-Model Bias Countermeasures）**：
  - 约束 Codex 的过度设计、过度严苛后置拦截与静默吞掉子进程 `stderr`；
  - 约束 Gemini 的过度乐观与真机部署盲区（强制只读 Diff Review + 目标板 ELF / SHA-256 / 进程映射 / NPU 实测验收）。
- **AI/策略集成通用铁律**：明示下游真实执行能力边界、隔离真实执行账本与模型自写笔记/未执行废帧、绝不靠调 Prompt 迁就有缺陷的本地门控、新增后置拦截前必测正例误杀率。
- **原生接口优先**：自建桥接或封装前，先核查原生头文件、导出二进制符号（`nm -D`）与既有配置开关。
- **Skill 瘦身守恒（Skill Hygiene）**：全局主文件严格去项目化、锁定单文件 **≤ 85 行**；单项目细节留在对应仓库的 `AGENTS.md` / `docs/`，跨 ≥2 个项目复现才提纯升格并合并淘汰旧条文。

## 多 IDE / Agent 适配总览

| 工具 / IDE | 适配文件 | 安装方式 |
| :--- | :--- | :--- |
| **Antigravity (AGY)** | `plugin.json` · `rules/AGENTS.md` · `skills/` | `./install.ps1 -Target antigravity` 或 clone 至 `~/.gemini/config/plugins/dual-agent-workbench` |
| **OpenAI Codex CLI** | `AGENTS.md` · `skills/dual-agent-workbench/SKILL.md` | `./install.ps1 -Target codex`（写入 `~/.codex/skills/` 或项目 `.agents/skills/`） |
| **Claude Code** | `.claude-plugin/plugin.json` · `.claude-plugin/marketplace.json` · `skills/` | `/plugin marketplace add M1chael0919/dual-agent-workbench` 或 `./install.ps1 -Target claude` |
| **Cursor** | `.cursor/rules/dual-agent-workbench.mdc` · `skills/` | `./install.ps1 -Target cursor`（可加 `-ProjectDir <repo>`） |
| **Gemini CLI** | `AGENTS.md` · `skills/dual-agent-workbench/SKILL.md` | `./install.ps1 -Target gemini` |

## 仓库结构

```text
dual-agent-workbench/
├── skills/dual-agent-workbench/SKILL.md    # 唯一正文来源（<= 85 行，全平台共用）
├── plugin.json                             # Antigravity 标准插件清单
├── rules/AGENTS.md                         # Antigravity 插件自动触发规则
├── .claude-plugin/
│   ├── plugin.json                         # Claude Code 插件清单
│   └── marketplace.json                    # Claude Code Marketplace 索引
├── .cursor/rules/dual-agent-workbench.mdc  # Cursor MDC 规则入口
├── AGENTS.md                               # Codex CLI / Gemini CLI / Windsurf 通用根入口
├── install.ps1 / install.sh                # 跨平台一键安装脚本
└── README.md
```

## 快速安装

- **Windows (PowerShell)**：
  ```powershell
  # 安装为 Antigravity 标准插件（支持 Plugins 页面一键热开关）
  .\install.ps1 -Target antigravity

  # 或一次性同步到全部本地已用的 IDE / CLI
  .\install.ps1 -Target all
  ```
- **Linux / macOS**：
  ```bash
  bash install.sh antigravity
  # 或全部同步：
  bash install.sh all
  ```
