---
name: prd-to-design
description: "需求澄清到技术方案端到端多 Agent 编排 SOP（轻 harness、重模型）：作为 `/orchestrator` 的前半段，在只读仓库前提下串联主控、`intake`、`researcher`、`griller-gpt`、`designer-agy`、`impl-writer`、`reviewer-gpt` + `reviewer-agy` 与 `spec-writer`，结合 `/tmp/p2d-<id>/` 冻结文件总线与轻/标准/重型分卷机制，端到端交付第一性原理、纯契约可编码 SSOT 与下游评审稿。用户丢入 PRD、会议纪要并希望系统澄清需求边界、产出高质量实施方案与评审稿时使用。"
argument-hint: "[PRD链接/文档] [会议纪要/逐字稿] [目标分支/备注]"
metadata:
  author: zsy
  version: '3.0.0'
---

# PRD 到技术方案端到端 SOP（`prd-to-design`）

定位为 `/orchestrator` 的**前半段孪生协议**：全程**只读仓库与线上、不开 worktree、不改代码**，100% 独立（无外部台账耦合）。本文件只管阶段流转、分工、冻结总线、熔断与闸门；细则归属下游 Skill（`grilling`、`codebase-design`、`design-doc-impl`、`design-doc-spec`）。

## 角色与生命周期

| 角色 | 默认执行器 | 核心职责与生命周期 |
|---|---|---|
| **主控** | 当前会话 | 串联阶段、澄清拍板、ROI/熔断裁决、维护 `/tmp/p2d-<id>/STATE.md` 与 `@worker` 路由（不亲读大段原文/PNG） |
| **`intake`（按需）** | Swarm 干净 worker / 子 Agent | 长 PRD/多文档摸底落 `prd-digest.md`（保留删除线与变更口径），回 ≤15 行速览，**用完即 `kill`** |
| **`researcher`** | `/gpt`（直调 `run_gpt.sh`） | Phase 0 现状/量级摸底 + Phase 2→3 定向排雷 + 随叫随派；stdout / `result_file` 输出，由主控转存 `baseline.md` / `pre-impl-hazards.md` |
| **`griller-gpt`** | `/gpt`（独立只读） | Phase 1 触发 `grilling` 后并行建设计树挖资金/状态/并发/存量盲区（stdout 由主控存 `grill-gpt.md`），随拍板 `--resume` |
| **`designer-agy`** | Swarm 短命 worker（无则 `/agy`） | Phase 2 争议模块盲出（`draft-agy.md`）、1 轮互评与**整链最小方案对照**；**锁定即 `kill`，禁复用进 Phase 4** |
| **`impl-writer`** | Swarm **干净新开（禁 `fork`）** | Phase 3 仅读冻结总线落 5 块纯契约 `impl.md`、自查、写飞书回读（跳过内置复核）；Phase 4 改稿（大改/熔断换干净实例），结项 `kill` |
| **`reviewer-gpt` + `reviewer-agy`** | `/gpt` 干净新开（R1/契约大改 R2 默认 `--effort high`）+ Swarm 干净新开（**禁 `fork`**；无则 `/agy`） | Phase 4 **干净上下文异构双审**：聚焦外部契约、DB/索引、并发/事务不变量与依赖装配（详报存 `review-*.md`），结项 `kill` |
| **`spec-writer`** | Swarm 干净新开（**禁 `fork`**）/ 子 Agent | Phase 5 按封板 SSOT（记 `revision_id`）生成评审稿，交付后 `waiting` 供重渲，结项 `kill` |

> **四条硬红线**：
> 1. **冻结文件总线**：标准/重型支持 `swarm` 时，Phase 0 首步 `swarm(action="title")`（worker 一律 `workspace: "inherit"` 只读）。固定在 `/tmp/p2d-<id>/` 维护：`STATE.md`（≤25 行、锁 `<target-ref>@<commit>` 与飞书版本）、`prd-digest.md`、`baseline.md`、`decisions.md`、`architecture.md`、`pre-impl-hazards.md`（按需）；拍板或硬契约变更先刷新对应文件再派下游；各角色仅回 ≤15 行摘要。
> 2. **异构直调与只读禁写盘**：`/gpt` 角色直走 `run_gpt.sh`；Phase 2 盲出交卷前不贴留言板防泄题。所有 `--sandbox read-only` worker（如 `researcher`、`griller-gpt`、`reviewer-gpt`）**严禁直接写报告文件**，一律经 stdout / `result_file` 输出，由主控转存 `/tmp/p2d-<id>/baseline*.md`、`pre-impl-hazards.md` 等冻结文件。
> 3. **全下游隔离**：`designer-agy` 锁定即 `kill`；Phase 3 `impl-writer`、Phase 4 双审与 Phase 5 `spec-writer` 一律**干净新开（禁 `fork` 脏历史）**，只读冻结总线。
> 4. **人工闸门与主权**：Phase 1（`grilling`）、Phase 3（`design-doc-impl`）、Phase 5（`design-doc-spec`）须人工触发，Phase 4 实施稿落盘后自动触发；**改业务范围、资金底线、人工责任或架构选型的简化必交用户拍板**；短命 worker 用完即 `kill`，常驻阶段间 `waiting`，结项统一 `kill`。

## 轻重分级

- **轻量快车道**：单服务小改、无新表/无资金/无复杂并发 → 不启 Swarm，跳过 `griller-gpt`、Phase 2 盲出与 Phase 4 双审，主控对照三道门禁自检后直接完成 Phase 3（及按需 Phase 5）。
- **标准全流程（默认）**：跨模块/跨服务、涉及资金/权益/状态机/新表/异步切流或大改老逻辑 → 单卷 Phase 0 → Phase 5。
- **重型分卷**：大单体多存量应用改造 + 独立新服务/复杂状态机 → Phase 2 按**独立故障域/契约面**拆为 2 份解耦 SSOT（隔离在 `/tmp/p2d-<id>/part-a/` 与 `part-b/`），先冻结 A；B 的 Phase 2→4 作者与双审必读 `part-a/impl.md` 并在 B 的 R1 核验跨卷端到端语义；反向改到 A 共享契约须解冻 A 定域复验，两卷均绿方可整体封板。

## 六阶段端到端流程

每次进入新阶段在回复开头标明进度（如 `【Phase 1/5｜对齐业务全景与底线边界】`）并刷新 `STATE.md`；压缩恢复先读 `STATE.md` 对齐基准 commit 与冻结文件。

### Phase 0｜摸清现状与数据量级（只读）
1. **建盘与锁基线**：标准/重型首步 `swarm(action="title")`；核清 `HEAD` vs 目标 `origin/<target-branch>` vs 关联未上线分支，将 `<target-ref>@<commit>` 锁定至 `STATE.md` 与 `baseline.md` 首行（全程按该 commit 实核）；存在 `docs/arch-rules/INDEX.md` 时按需加载命中域规则。长 PRD/多文档派短命 `intake` 落 `prd-digest.md` 后即 `kill`。
2. **现状与定档**：派 `researcher`（`/gpt` 只读，禁直接写盘）调研核心表/接口、调用方与线上量级，主控将 stdout / `result_file` 转存 `baseline.md` 并在首部锁定 **《真实流量与风险锚点》**（日常/峰值单量与人工兜底边界），回报半页现状卡并**显式声明命中档位（轻量 / 标准 / 重型分卷）**。（*拍板后全旁路/装配/版本排雷留到 Phase 2→3。*）

### Phase 1｜对齐业务全景与底线边界（**人工触发，禁自动调用 `grilling`**）
1. **停下提醒**：Phase 0 完毕后提醒用户按需调用 `/grill-me`，等待触发。
2. **双引擎澄清**：触发后后台派发 `griller-gpt`（传 `prd-digest.md` + `baseline.md`），主控当轮同步走 1 个具象角色 Before → After 全景并抛首轮边界题；`griller-gpt` 交卷后去重并将净新增盲区标 `[GPT 补充]` 并入下轮 frontier，随拍板 `--resume`。
3. **提问纪律与冻结 `decisions.md`**：每轮抛整个 frontier（≤3～5 题），**单题只锁 1 个决策点**；可查事实外派 `researcher`；**纯文本输出问题与拍板单，严禁 `ask_question` 弹窗**。收敛后落盘 **`decisions.md`** 并输出 ≤10 行 **《拍板总账》**（标 `[已明示]` / `[沿用默认推荐]` / `[待产品确认]`）；用户修正总账后须刷新并等确认再进 Phase 2，确认后按授权回写 PRD 末章。

### Phase 2｜架构骨架、最小方案对照、拍板与定向排雷（`codebase-design` + `/gpt` + `designer-agy`）
先退回第一性原理求最干净终态（优先 0 兼容债、不造无消费方抽象）；重型需求先定分卷边界。
1. **争议模块盲出（按需，限 1～2 模块）**：同约束并行发 `/gpt`（`draft-gpt.md`，重一致性/并发/性能）与 `designer-agy`（`draft-agy.md`，重极简深模块与可维护性）盲出；明显分叉时至多 1 轮互评。
2. **整链最小方案对照与删检**：融合后由 `designer-agy` 对最复杂 1～2 条主链并列对比「推荐方案 vs 仅守底线的最小可行方案」（持久状态、跨服务协调、业务让步），证明复杂度值得购买后**立即 `kill designer-agy`**。
3. **呈交拍板与三道硬门禁**：呈交 ①《架构骨架导读》、②《新增重资产账单》（含最小方案对照）、③《关键技术决策拍板单》（`A（推荐）`/`B`/`C`…，按真实可行路线如实列出、不强凑二选一 + 收益代价），并过三门禁：
   - **门禁 A（目标分支实证）**：复用能力与内部行为按锁定 commit 实核源码，禁凭方法名猜。
   - **门禁 B（风险分级与账实底线）**：守住不算错钱、不改错状态、不撕裂第三方外部账实一致；极低概率异常优先「守底线 + 告警人工兜底」。
   - **门禁 C（删检、存量处置与放大核查）**：新增资产须证既有结构不可替代，删改字段/语义须反查下游读方与告警；**存量同域处置**：主干已有同功能/同域代码时，须在 `impl.md §2` 显式写明 `权威路径 / 原地演进 / 待删旧代码`，严禁双轨叠加；涉及停写旧表或存量数据切流时，须在拍板单与 `impl.md §2` 明确是否将**幂等数据回填与只读切流审计脚本**纳入交付范围；**批量/同步放大**：核查批处理与同步路径基数，禁止隐藏逐项 N+1 DB/RPC 往返。
4. **冻结 `architecture.md` + 定向排雷**：拍板后落盘 `architecture.md`（同步刷新 `decisions.md` / `STATE.md`）。凡动老表/老索引、新建 App/共享依赖或关键中间件保障，进 Phase 3 前必派 `researcher`（只读输出由主控转存）对照 `design-doc-impl/references/high-risk-checks.md` 排雷，落 **`pre-impl-hazards.md`**（推翻选型先回用户微调）。

### Phase 3｜SSOT 纯契约实施方案（**人工触发，禁自动调用 `design-doc-impl`**）
1. **停下提醒**：Phase 2 完毕提醒用户按需调用 `/design-doc-impl <目标文档链接>`（重型分卷逐卷触发）。
2. **干净隔离执行**：Swarm **干净新开 `impl-writer`（禁 `fork`）**，仅喂冻结总线（`prd-digest.md` + `baseline.md` + `pre-impl-hazards.md` + `decisions.md` + `architecture.md`），按 5 块纯契约框架落 `impl.md`（消解 `pre-impl-hazards.md`、≤25–35 KB、跳过内置复核），写飞书回读，回 ≤15 行摘要并 `waiting`（阻塞编码未核实项标 `待拍板`）。

### Phase 4｜异构双审、分类路由、复杂度熔断与封板（**实施稿落盘后自动触发**）
1. **R1 异构双审（聚焦硬契约、DB 与并发不变量）**：并行派发全新 `/gpt`（`reviewer-gpt`，标准/重型默认 `--effort high`）与干净新开 Swarm worker（`reviewer-agy`，严禁 `fork`；无 Swarm 走 `/agy`），均读 `baseline.md` + `pre-impl-hazards.md` + `decisions.md` + `impl.md`（`reviewer-agy` 另读 `prd-digest.md` + `architecture.md`；分卷 B 另读 `part-a/impl.md`）：
   - **共同聚焦**：按锁定 commit 核实源码、`pre-impl-hazards.md` 消解，紧盯**外部接口/MQ 契约、DB 表/索引与存量兼容、状态机/并发/事务/资金不变量**（每条附 `初态 → 事件序 → 错误结果 → 源码锚点`）。
   - **各自加码**：`reviewer-gpt` 加码传递依赖、自动配置、锁定版本框架语义与多步并发交错（防太松）；`reviewer-agy` 加码 `decisions.md` 覆盖、跨章可执行性推演、`docs/arch-rules/` 合规及**过紧/膨胀审计**（标出混入 `impl.md` 的代码配方、源码行号、过度加锁或可留白条款，要求删减）。
   - **风险定级**：按「违背资金/不可逆底线 → 正常/承诺重试可触发 → 检测止损与恢复能力 → 真实量级」定级；**时序步骤数 ≠ 独立异常数**，多独立极端异常叠加的理论反例标 `[低概率理论边界]` 归 P2。
2. **按问题类型路由（严禁把代码配方逼进 `impl.md`）与复杂度硬熔断**：
   - **分类路由**：
     - **外部契约 / DB 索引 / 并发与业务不变量缺陷** → 抽象翻译为契约、不变量或踩坑清单「必过结果」回写 `impl.md` 唯一章节；
     - **局部 Java 伪代码 / 私有拆法 / 变量名 / 行号修法建议** → **严禁写入 `impl.md`**（交编码阶段 `coder` 自主决定或直接丢弃）；
     - **过紧或膨胀条款** → 直接从 `impl.md` 删减留白。
   - **复杂度硬熔断**：同一子机制 R1 出现 **≥3 条去重独立 P0/P1**，或修复须新增独立持久状态 / 跨服务协调 / 墓碑、为非资金链路叠多态锁/Lua、或在主链回溯审计表时，**立即熔断禁止 `@impl-writer` 叠补丁**——呈交降维替代方案待用户拍板并同步刷新冻结文件后改稿（熔断重构至多重置 1 次 R1 计数）。
   - **按链重整**：改稿须按端到端主链整体重整（架构大改或熔断时 `kill` 旧 `impl-writer` 换干净新开），新添源码级守卫前必 `git show <target-ref>:...` 实核，反推正常/重试/补偿/对账/异构通道/序列化 6 个交叉面。
3. **防锚定复审与封板红线**：
   - **复审纪律**：凡改稿动了硬契约（表/索引、状态机、锁/事务、装配、RPC/MQ 签名或重资产），**R2 必须干净新开双审**（`reviewer-gpt` 保持 `--effort high`，禁偷懒 `--resume low`），传入上轮 `review-*.md` + 裁决 + 改稿 diff；仅纯文案/常量微调可 `--resume` 速核。R2 主核 R1 闭合与本次改动无新 P0/高危 P1（遇漏网真 P0 仍须报，禁发散 P2）。
   - **封板红线**：`未关闭 P0/高危 P1 == 0` 且 `阻塞编码未决项 == 0` 且 `decisions.md 全覆盖` 且 `最新硬契约已复验`。若 R2 仍改硬契约，补最后 1 轮极窄定域复验（R3）；全流程最多 `R1 + R2 + 必要时 R3`，达上限仍不满足红线须停下上报用户决断，绝不带病放行。

### Phase 5｜下游评审稿与结项清场（**人工触发，禁自动调用 `design-doc-spec`**）
1. **停下提醒**：Phase 4 达封板红线后提醒用户按需调用 `/design-doc-spec <目标评审稿链接>`（或直接回复“结项”进编码交接）。
2. **干净外派与联动**：干净新开 `spec-writer`（严禁 `fork`），传封板 SSOT（含最新 `revision_id`）+ PRD + 目标链接 + 评审重点，交付并保留 `.excalidraw.json` 至 `/tmp/p2d-<id>/diagrams/`。打磨期仅改措辞/配图直接 `@spec-writer`；**若改已封板硬契约，先同步刷新 `decisions.md` 与 SSOT（`@impl-writer`）并极窄复验，再刷新评审稿**。
3. **结项交付**：给出可直接粘贴到 `/orchestrator` 的编码交接摘要（实施稿链接与 `revision_id`、锁定 commit、核心范围与分卷顺序）；用户确认结项后一次性 `kill` 全部常驻 worker 并按需清理 `/tmp/p2d-<id>/`。
