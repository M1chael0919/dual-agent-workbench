# Dual-Agent Workbench · 未来开发清单（Roadmap）

本清单记录已明确方向、暂缓实现的后续增强项，按优先级排列。

## P1 · 自动接棒（Auto-Handoff / Context Relay）
解决长任务或上下文接近 ~50% 时仍需人工从看板复制接棒指令、再粘贴进新窗口的摩擦：

1. **零复制接棒指针（`.ai-tasks/HANDOFF.md`，Codex + Antigravity 通用）**
   - 每次阶段结束或上下文接近阈值时，自动生成/更新仓库级 `.ai-tasks/HANDOFF.md`（记录当前唯一活跃任务 slug、基线分支、已完成阶段与下一步最小动作）。
   - 新开任意会话窗口只需输入「`接棒`」（无需回看板复制指令），Agent 自动读取 `HANDOFF.md` 无缝续跑。
2. **全自动阶段接力（Fresh-Context Relay）**
   - 在 Antigravity / 外层编排器（`codex-supervisor` 或 Antigravity 本地 `conversations` API）中增加阶段接力钩子：完成 `01_context → 02_plan → 03_review → 04_delivery` 任一阶段后，自动拉起一个全新干净上下文的进程/会话接力下一阶段，彻底避免长对话压缩掉智。

## P2 · 看板历史归档折叠与里程碑汇总
- 当单项目已完成的历史演进链超过 N 条时，支持按日期/功能主题一键折合成单张「里程碑摘要卡」，进一步放大当前正在推进的任务视野。
