---
name: prd-to-design
description: "需求澄清到技术方案端到端多 Agent 编排 SOP（轻 harness、重模型）：作为 `/orchestrator` 的前半段，在只读仓库前提下串联主控、`intake`、`researcher`、`griller-gpt`、三极正交设计切磋（`designer-agy-min` / `designer-agy-arch` / `designer-gpt-rigor`）、`impl-writer`、`reviewer-gpt` + `reviewer-agy` 与 `spec-writer`，结合 `/tmp/p2d-<id>/` 冻结文件总线与轻/标准/重型分卷机制，端到端交付第一性原理、纯契约可编码 SSOT 与下游评审稿。用户丢入 PRD、会议纪要并希望系统澄清需求边界、产出高质量实施方案与评审稿时使用。"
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
| **`intake`（按需）** | Swarm 干净 worker（`gemini-4-neon-high`）/ 子 Agent | 长 PRD/多文档摸底落 `prd-digest.md`（保留删除线与变更口径），回 ≤15 行速览，**用完即 `kill`** |
| **`researcher`** | `/gpt`（直调 `run_gpt.sh`） | Phase 0 现状/量级摸底 + Phase 2→3 定向排雷 + 随叫随派；`--save-result` 直落 `baseline.md` / `pre-impl-hazards.md` |
| **`griller-gpt`** | `/gpt`（独立只读） | Phase 1 触发 `grilling` 后并行建设计树挖资金/状态/并发/存量盲区（`--save-result` 落 `grill-gpt.md`），随拍板 `--resume` |
| **`designer-agy-min`** | Swarm 短命 worker（`gemini-4-neon-high`；无则 `/agy --mode plan`） | Phase 2 **极简减法派**：仅守底线的 0 冗余资产、最小状态面方案与 1 轮定点攻防（最小方案对照基线）；**锁定即 `kill`，禁复用进 Phase 3/4** |
| **`designer-agy-arch`** | Swarm 短命 worker（固定异构 `gemini-4-carbon-high`；无则 `/agy --model gemini-4-carbon-high --mode plan`） | Phase 2 **领域深模块派**：高内聚边界、存量同域收口（权威路径/待删旧代码）、零历史兼容债与 1 轮定点攻防；**锁定即 `kill`，禁复用进 Phase 3/4** |
| **`designer-gpt-rigor`** | `/gpt`（`run_gpt.sh --sandbox read-only --effort high`） | Phase 2 **一致性与风控派**：并发交错、资金/状态机底线、DB 索引/执行计划、MQ 幂等补偿与 N+1 放大，R1 盲出 + R2 定点攻防（`--save-result` 落盘） |
| **`impl-writer`** | Swarm **干净新开（禁 `fork`）** | Phase 3 仅读冻结总线落 5 块纯契约 `impl.md`、自查、写飞书回读（跳过内置复核）；Phase 4 改稿（大改/熔断换干净实例），结项 `kill` |
| **`reviewer-gpt` + `reviewer-agy`** | `/gpt` 干净新开（R1/契约大改 R2 默认 `--effort high`）+ Swarm 干净新开（固定 `gemini-4-carbon-high`，**禁 `fork`**；无则 `/agy --model gemini-4-carbon-high --mode plan`） | Phase 4 **干净上下文异构双审**：聚焦外部契约、DB/索引、并发/事务不变量与依赖装配（详报存 `review-*.md`），结项 `kill` |
| **`spec-writer`** | Swarm 干净新开（`gemini-4-neon-high`，**禁 `fork`**）/ 子 Agent | Phase 5 按封板 SSOT（记 `revision_id`）生成评审稿，交付后 `waiting` 供重渲，结项 `kill` |

> **四条硬红线**：
> 1. **冻结文件总线**：标准/重型支持 `swarm` 时，Phase 0 首步 `swarm(action="title")`（worker 一律 `workspace: "inherit"` 只读）。固定在 `/tmp/p2d-<id>/` 维护：`STATE.md`（≤25 行、锁 `<target-ref>@<commit>` 与飞书版本）、`prd-digest.md`、`baseline.md`、`decisions.md`、`architecture.md`、`pre-impl-hazards.md`（按需）；拍板或硬契约变更先刷新对应文件再派下游；各角色仅回 ≤15 行摘要。
> 2. **异构直调与只读禁写盘**：`/gpt` 角色直走 `run_gpt.sh`；Phase 2 三方盲出交卷前**绝不贴留言板防锚定泄题**。所有 `--sandbox read-only` worker **严禁自行写盘**，统一通过 `run_gpt.sh --save-result <冻结文件路径>` 由外层脚本在成功非空时原子落盘。
> 3. **全下游隔离**：`designer-agy-min` 与 `designer-agy-arch` 锁定即 `kill`；Phase 3 `impl-writer`、Phase 4 双审与 Phase 5 `spec-writer` 一律**干净新开（禁 `fork` 脏历史）**，只读冻结总线。
> 4. **人工闸门与主权**：Phase 1（`grilling`）、Phase 3（`design-doc-impl`）、Phase 5（`design-doc-spec`）须人工触发，Phase 4 落盘后自动触发；**改业务范围、资金底线、人工责任或架构选型的简化必交用户拍板**；短命 worker 用完即 `kill`，常驻阶段间 `waiting`，结项统一 `kill`。

## 轻重分级

- **轻量快车道**：低不可逆风险、单点影响且无复杂并发/状态/权限变更 → 不启 Swarm，跳过 `griller-gpt`、Phase 2 三方切磋与 Phase 4 双审，主控对照三门禁自检后直入 Phase 3（及按需 Phase 5）。
- **标准全流程（默认）**：跨模块/跨服务、涉资金/权限/状态机/新表/异步切流或大改老逻辑 → 单卷 Phase 0 → Phase 5。
- **重型分卷**：多独立故障域或契约面 → Phase 2 按**故障域/契约面**拆卷（隔离于 `/tmp/p2d-<id>/<part>/`），按依赖冻结；下游卷 Phase 2→4 必读前置卷 `impl.md` 并在 R1 核跨卷语义；反改共享契约须解冻前置卷定域复验，全绿方可整体封板。

## 六阶段端到端流程

每次进入新阶段在回复开头标明进度（如 `【Phase 1/5｜对齐业务全景与底线边界】`）并刷新 `STATE.md`；压缩恢复先读 `STATE.md` 对齐基准 commit 与冻结文件。

### Phase 0｜摸清现状与数据量级（只读）
1. **建盘与锁基线**：标准/重型首步 `swarm(action="title")`；核清 `HEAD` vs 目标 `origin/<target-branch>` vs 关联未上线分支，将 `<target-ref>@<commit>` 锁定至 `STATE.md` 与 `baseline.md` 首行（全程按该 commit 实核）；存在 `docs/arch-rules/INDEX.md` 时按需加载命中域规则。长 PRD/多文档派短命 `intake` 落 `prd-digest.md` 后即 `kill`。
2. **现状与定档**：派 `researcher`（`/gpt` 只读，`--save-result /tmp/p2d-<id>/baseline.md`）调研核心表/接口、调用方与线上量级，首部锁 **《真实流量与风险锚点》**（日常/峰值单量与人工兜底边界），回半页现状卡并**声明档位（轻量 / 标准 / 重型分卷）**。（*拍板后全旁路/装配/版本排雷留 Phase 2→3。*）

### Phase 1｜对齐业务全景与底线边界（**人工触发，禁自动调用 `grilling`**）
1. **停下提醒**：Phase 0 完毕后提醒用户按需调用 `/grill-me`，等待触发。
2. **双引擎澄清**：触发后后台派发 `griller-gpt`（传 `prd-digest.md` + `baseline.md`），主控当轮同步走 1 个具象角色 Before → After 全景并抛首轮边界题；`griller-gpt` 交卷后去重并将净新增盲区标 `[GPT 补充]` 并入下轮 frontier，随拍板 `--resume`。
3. **提问纪律与冻结 `decisions.md`**：按决策依赖与用户认知负担分轮抛出 frontier，**单题只锁 1 个决策点**；可查事实外派 `researcher`；**纯文本输出问题与拍板单，严禁 `ask_question` 弹窗**。收敛后落盘 **`decisions.md`** 并输出精简 **《拍板总账》**（标 `[已明示]` / `[沿用默认推荐]` / `[待产品确认]`）；用户修正总账后须刷新并等确认再进 Phase 2，确认后按授权回写 PRD 末章。

### Phase 2｜核心架构三极切磋、反缝合收敛、拍板与定向排雷（`codebase-design` + Neon + Carbon + GPT `high`）
先退回第一性原理求最干净终态（优先 0 兼容债、不造无消费方抽象）；重型需求先定分卷边界。范围聚焦**核心架构与有真实分歧的关键主链**（不浪费在常规 CRUD/配表细节；无实质分歧或轻量快车道直接跳过三方切磋）。
1. **R1｜三极正交盲出（3 路并行，交卷前禁互看防泄题）**：同读冻结总线（`prd-digest.md` + `baseline.md` + `decisions.md`），绑定互不重叠的目标函数各交一份精简结构化草案（禁写代码配方）：
   - `designer-agy-min`（`draft-agy-min.md`，`gemini-4-neon-high` 极简减法派）：不加多余新表/新中间件/新状态机，靠既有结构 + 告警人工兜底守底线（最小可行基线）；
   - `designer-agy-arch`（`draft-agy-arch.md`，`gemini-4-carbon-high` 领域深模块派）：高内聚边界、存量同域收口（权威路径/待删旧代码）、合理扩展点与零兼容债；
   - `designer-gpt-rigor`（`draft-gpt-rigor.md`，一致性与风控派，`--effort high`）：资金/权益/状态机并发交错、DB 索引与执行计划、MQ 乱序幂等补偿与批量 N+1 放大。
   每份草案须包含：核心骨架、新增重资产账单、核心不变量保障、存量处置，以及**「本方案主动放弃/妥协了什么」**。
2. **R2｜1 轮定点攻防（3 路并行，无实质分叉可直接跳过）**：主控将三份草案交叉发给三方（`designer-gpt-rigor` 保持 `--effort high`，可 `--resume` + `--save-result` 落 `critique-*.md`），每份精简回答 3 件事（禁重写第 4 份长方案、禁凑数）：
   - **致命挑战（Attack）**：指出另外两份最危险的硬伤（附源码锚点或反例路径，无则写无）；
   - **真金吸收（Adopt）**：哪项具体设计明显优于自己、值得吸收（无则写无）；
   - **拒绝缝合（Reject）**：哪些复杂建议 ROI 为负、属于过度防御，坚决不该加。
3. **主控反缝合融合（严禁 2:1 投票）、拍板与三道硬门禁**：以最小可行方案为复杂度基线做**加法审计**——无论由谁提出，**仅源码实证的底线破洞或长期正 ROI 的边界收口才允许加**；无法自动收敛的分歧原样交用户决断。完成后**立即 `kill designer-agy-min` 与 `designer-agy-arch`**，呈交 ①《架构骨架导读》、②《新增重资产账单》（对照最小基线）、③《关键技术决策拍板单》（`A（推荐）`/`B`/`C`…，按真实路线列明收益代价、不强凑二选一），并过三门禁：
   - **门禁 A（目标分支实证）**：复用能力与内部行为按锁定 commit 实核源码，禁凭方法名猜。
   - **门禁 B（风险分级与账实底线）**：守住不算错钱、不改错状态、不撕裂第三方外部账实一致；极低概率异常优先「守底线 + 告警人工兜底」。
   - **门禁 C（删检、存量处置与放大核查）**：新增资产须证既有结构不可替代，删改字段/语义须反查下游读方与告警；**存量同域处置**：主干已有同功能/同域代码时，须在 `impl.md §2` 显式写明 `权威路径 / 原地演进 / 待删旧代码`，严禁双轨叠加；**批量/同步放大**：核查批处理与同步路径基数，禁止隐藏逐项 N+1 DB/RPC 往返。
4. **冻结 `architecture.md` + 定向排雷**：拍板后落盘 `architecture.md`（同步刷新 `decisions.md` / `STATE.md`）。凡动老表/老索引、新建 App/共享依赖或关键中间件保障，进 Phase 3 前必派 `researcher`（`--save-result /tmp/p2d-<id>/pre-impl-hazards.md`）对照 `design-doc-impl/references/high-risk-checks.md` 排雷（推翻选型先回用户微调）。

### Phase 3｜SSOT 纯契约实施方案（**人工触发，禁自动调用 `design-doc-impl`**）
1. **停下提醒**：Phase 2 完毕提醒用户按需调用 `/design-doc-impl <目标文档链接>`（重型分卷逐卷触发）。
2. **干净隔离执行**：Swarm **干净新开 `impl-writer`（禁 `fork`）**，仅喂冻结总线（`prd-digest.md` + `baseline.md` + `pre-impl-hazards.md` + `decisions.md` + `architecture.md`），按 5 块纯契约框架落 `impl.md`（消解 `pre-impl-hazards.md`、≤25–35 KB、跳过内置复核），写飞书回读，回 ≤15 行摘要并 `waiting`（阻塞编码未核实项标 `待拍板`）。

### Phase 4｜异构双审、分类路由、复杂度熔断与封板（**实施稿落盘后自动触发**）
1. **R1 异构双审（聚焦硬契约、DB 与并发不变量）**：并行派发全新 `/gpt`（`reviewer-gpt`，标准/重型默认 `--effort high`）与干净新开 Swarm worker（`reviewer-agy`，固定 `gemini-4-carbon-high`，禁 `fork`；无 Swarm 走 `/agy --model gemini-4-carbon-high --mode plan`），均读 `baseline.md` + `pre-impl-hazards.md` + `decisions.md` + `impl.md`（`reviewer-agy` 另读 `prd-digest.md` + `architecture.md`；分卷 B 另读 `part-a/impl.md`）：
   - **共同聚焦**：按锁定 commit 核实源码、`pre-impl-hazards.md` 消解，紧盯**外部接口/MQ 契约、DB 表/索引与存量兼容、状态机/并发/事务/资金不变量**（每条附 `初态 → 事件序 → 错误结果 → 源码锚点`）。
   - **各自加码**：`reviewer-gpt` 加码传递依赖、自动配置、锁定版本框架语义与多步并发交错（防太松）；`reviewer-agy` 加码 `decisions.md` 覆盖、跨章可执行性推演、`docs/arch-rules/` 合规及**过紧/膨胀审计**（标出混入 `impl.md` 的代码配方、源码行号、过度加锁或可留白条款，要求删减）。
   - **风险定级**：按「违背资金/不可逆底线 → 正常/承诺重试可触发 → 检测止损与恢复能力 → 真实量级」定级；**时序步骤数 ≠ 独立异常数**，多独立极端异常叠加的理论反例标 `[低概率理论边界]` 归 P2。
2. **按问题类型路由（严禁把代码配方逼进 `impl.md`）与复杂度硬熔断**：
   - **分类路由**：
     - **外部契约 / DB 索引 / 并发与业务不变量缺陷** → 抽象翻译为契约、不变量或踩坑清单「必过结果」回写 `impl.md` 唯一章节；
     - **局部 Java 伪代码 / 私有拆法 / 变量名 / 行号修法建议** → **严禁写入 `impl.md`**（交编码阶段 `coder` 自主决定或直接丢弃）；
     - **过紧或膨胀条款** → 直接从 `impl.md` 删减留白。
   - **复杂度熔断**：若修复需**推翻已拍板责任边界、数据模型、一致性保障或核心业务假设**，或局部修补已无法自洽，**立即熔断禁 `@impl-writer` 叠补丁**——呈交降维替代方案待拍板并刷新冻结文件后改稿。
   - **按链重整**：改稿按端到端主链重整（大改或熔断时 `kill` 旧 `impl-writer` 干净新开），新添源码守卫前必 `git show <target-ref>:...` 实核，并核查重试、补偿、对账、异构通道与序列化等交叉面。
3. **防锚定复审与封板红线**：
   - **复审纪律**：凡改稿动了硬契约（表/索引、状态机、锁/事务、装配、RPC/MQ 签名或重资产），复审范围、人数与是否新开按风险定（`reviewer-gpt` 保持 `--effort high`，禁 `--resume low`），传上轮 `review-*.md` + 裁决 + diff；纯文案微调可 `--resume` 速核。主核闭合与无新 P0/高危 P1（漏网真 P0 仍须报，禁发散 P2）。
   - **封板红线**：`未关闭 P0/高危 P1 == 0` 且 `阻塞编码未决项 == 0` 且 `decisions.md 全覆盖` 且 `最新硬契约已复验`。反复出现新根因或迟迟不收敛时停下上报用户决断，绝不带病放行。

### Phase 5｜下游评审稿与结项清场（**人工触发，禁自动调用 `design-doc-spec`**）
1. **停下提醒**：Phase 4 达封板红线后提醒用户按需调用 `/design-doc-spec <目标评审稿链接>`（或直接回复“结项”进编码交接）。
2. **干净外派与联动**：干净新开 `spec-writer`（严禁 `fork`），传封板 SSOT（含最新 `revision_id`）+ PRD + 目标链接 + 评审重点，交付并保留 `.excalidraw.json` 至 `/tmp/p2d-<id>/diagrams/`。打磨期仅改措辞/配图直接 `@spec-writer`；**若改已封板硬契约，先同步刷新 `decisions.md` 与 SSOT（`@impl-writer`）并极窄复验，再刷新评审稿**。
3. **结项交付**：输出可直粘 `/orchestrator` 的编码交接摘要（实施稿链接与 `revision_id`、锁定 commit、核心范围与分卷顺序；`/flow new` 托管下需自动开窗时复用 `~/.agents/skills/flow/scripts/handoff_window.py`）；用户确认结项后一次性 `kill` 全部常驻 worker 并按需清理 `/tmp/p2d-<id>/`。
