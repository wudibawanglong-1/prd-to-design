---
name: prd-to-design
description: "需求澄清到技术方案端到端多 Agent 编排 SOP（轻 harness、重模型）：作为 `/orchestrator` 的前半段，在只读仓库前提下串联主控、`intake`（按需短命读料）、`researcher`（`/gpt` 代码/线上摸底与拍板后定向排雷）、`griller-gpt`（`/gpt` 独立双引擎拷问）、`designer-agy`（Phase 2 盲出、整链最小方案对照与删检，用完即杀）、`impl-writer`（干净隔离读冻结文件总线写实施稿）、`reviewer-gpt` + `reviewer-agy`（Phase 4 互补双审与复杂度硬熔断）与 `spec-writer`（干净隔离评审稿作者），结合 `/tmp/p2d-<id>/` 冻结文件总线与轻/标准/重型分卷机制，端到端交付第一性原理、高置信可编码 SSOT 与评审稿。用户丢入 PRD、会议纪要/逐字稿并希望系统澄清需求边界、产出高质量实施方案与评审稿时使用。"
argument-hint: "[PRD链接/文档] [会议纪要/逐字稿] [目标分支/备注]"
metadata:
  author: zsy
  version: '2.2.3'
---

# PRD 到技术方案端到端 SOP（`prd-to-design`）

定位为 `/orchestrator` 的**前半段孪生编排协议**：全程**只读代码仓与线上环境、不开 worktree、不改业务代码**。本文件只管阶段流转、角色分工、文件总线、复杂度熔断与封板闸门；具体澄清/设计/检查/写作细则分别归属下游 Skill（`grilling`、`codebase-design`、`design-doc-impl` 及 `references/high-risk-checks.md`、`design-doc-spec`），不在本文件重复堆砌单仓技术细则。

## 角色与互补分工

| 角色 | 默认执行器 | 核心职责与生命周期 |
|---|---|---|
| **主控（当前会话）** | 当前会话 | 串联阶段、主持澄清、呈交骨架与拍板单、ROI 与复杂度熔断裁决、维护 `/tmp/p2d-<id>/STATE.md` 并路由 `@worker`（Swarm 模式下卸掉大 XML/全文/PNG 重 IO；无 Swarm 或快车道时亲写 SSOT） |
| **`intake`（按需）** | Swarm 干净 worker / 子 Agent | 长 PRD、多篇文档（会议逐字稿/前置方案）或跨仓前端/BFF 摸底：落 `prd-digest.md`（保留删除线与变更口径），回 ≤15 行速览，**用完即 `kill`** |
| **`researcher`** | `/gpt`（直调 `run_gpt.sh`） | **Phase 0 现状/量级摸底 + Phase 2→3 拍板落点定向排雷 + 中途随叫随派**：源码调用链、存量全旁路、线上只读与数据量级核实，落 `baseline.md`（不代写面向人文档） |
| **`griller-gpt`** | `/gpt`（独立只读会话） | Phase 1 用户触发 `grilling` 后后台并行启动（与 `researcher` 隔离），构建设计树挖资金/状态/并发/存量盲区，明细落 `grill-gpt.md`，随拍板 `--resume` 推进 |
| **`designer-agy`** | Swarm 短命 worker（无 Swarm 走 `/agy`） | Phase 2 参与核心争议模块盲出（`draft-agy.md`）、1 轮互评、**整链最小方案对照**与删检；**Phase 2 锁定即 `kill`，严禁复用进 Phase 4** |
| **`impl-writer`** | Swarm **干净新开 worker（严禁 `fork`）** | Phase 3 仅喂冻结文件总线（`prd-digest.md` + `baseline.md` + `pre-impl-hazards.md` + `decisions.md` + `architecture.md`）执行 `design-doc-impl`（落 `impl.md`、自查、写飞书回读，跳过其内置独立子代理复核）；Phase 4 唤醒改稿（若触发结构大改或熔断则 `kill` 换干净实例重写），阶段间 `waiting` 休眠，结项统一 `kill` |
| **`reviewer-gpt` + `reviewer-agy`** | `/gpt` 新干净会话（R1 与结构改稿 R2 默认 `--effort high`） + Swarm 干净新开 worker（**严禁 `fork`**；无 Swarm 走 `/agy`） | Phase 4 **100% 干净上下文异构双审（共同兜底 + 各自加码，均必读 `baseline.md` + `pre-impl-hazards.md` + `decisions.md` + `impl.md`）**：双方共同逐行核实源码抓硬 Bug；`reviewer-gpt` 加码依赖装配、`.m2` 框架锁定版本 jar 源码与多步并发交错，`reviewer-agy` 加码 `decisions.md` 覆盖、跨章副作用可执行性推演、瘦身与过紧审计及 `arch-rules` 合规；明细落 `review-gpt.md` / `review-agy.md`，结项统一 `kill` |
| **`spec-writer`** | Swarm 干净新开 worker（**严禁 `fork`**）/ `self` 子 Agent | Phase 5 严格依据封板 SSOT 执行 `design-doc-spec`（正文、出图与 PNG 目检、写飞书互链、保留 `.excalidraw.json`）；交付后 `waiting` 休眠供打磨期重渲，结项统一 `kill` |

> **四条真硬红线（轻 harness，其余交重模型自主判断）**：
> 1. **Swarm 开场建盘与冻结文件总线**：标准/重型流程且宿主支持 `swarm` 时，Phase 0 首步调 `swarm(action="title")` 建盘（所有 worker 一律 `workspace: "inherit"` 只读）。固定在 `/tmp/p2d-<id>/` 维护冻结事实源：`STATE.md`（≤25 行进度、锁定 `<target-ref>@<commit>` 与飞书版本，支撑跨压缩自愈）、`prd-digest.md`、`baseline.md`、`decisions.md`、`architecture.md`、`pre-impl-hazards.md`（按需）；**任何阶段重新拍板或改硬契约后，派发干净作者/审官前须先同步刷新受影响的冻结文件与 `STATE.md`**；各角色仅回报 ≤15 行摘要，主控不亲读大段飞书 XML、实施稿全文或 PNG 配图。
> 2. **异构直调不套壳**：`/gpt` 角色继续直走 `run_gpt.sh` 保持真异构；Phase 2 盲出在两边交卷前不贴公共留言板防泄题。
> 3. **全下游严格上下文隔离**：Phase 2 `designer-agy` 锁定即 `kill`；Phase 3 `impl-writer`、Phase 4 双审与 Phase 5 `spec-writer` 一律**干净新开（严禁 `fork` 脏历史）**，只读冻结文件总线，彻底杜绝废案回魂与作者盲区。
> 4. **人工闸门、主权边界与休眠清场**：Phase 1（`grilling`）、Phase 3（`design-doc-impl`）、Phase 5（`design-doc-spec`）须等用户手动触发，Phase 4 实施稿落盘后自动触发；**任何改变已确认业务范围、资金底线、人工责任或关键架构选型的降维/简化必须交用户拍板，主控不得越权静默裁撤**；短命 worker 用完即 `kill`，常驻 worker 阶段间 `waiting` 休眠，结项统一 `kill`。

## 轻重分级

- **轻量快车道**：单服务小改动、无新表/无资金/无复杂并发 → 不启 Swarm，跳过 `griller-gpt`、Phase 2 盲出与 Phase 4 双审，主控对照三道门禁自检后直接完成 Phase 3（及按需 Phase 5）。
- **标准全流程（默认）**：跨模块/跨服务、涉及资金/权益/状态机/新表/异步切流或大改老逻辑 → 走单卷 Phase 0 → Phase 5。
- **重型分卷**：同时包含**大单体多存量应用改造**与**独立新服务/复杂状态机** → Phase 2 按**独立故障域/契约面**拆为 2 份解耦 SSOT（分卷产物隔离在 `/tmp/p2d-<id>/part-a/` 与 `part-b/`，如 `Part A：上下游最小标准契约` 与 `Part B：新系统核心引擎`），先冻结 A；**B 的 Phase 2→4 作者与双审必读 `part-a/impl.md` 并在 B 的 R1 同步核验跨卷端到端语义（请求响应/幂等/事务/失败/对账）；若反向改到 A 共享契约须解冻 A 定域复验，两卷均绿且跨卷一致方可整体封板**。

## 六阶段端到端流程

每次进入新阶段先在回复开头标明进度（如 `【Phase 1/5｜对齐业务全景与底线边界】`）并刷新 `STATE.md`；长会话压缩恢复时先读 `STATE.md` 对齐基准 commit、当前阶段与已冻结文档。

### Phase 0｜摸清现状与数据量级（只读）
1. **建盘、锁精确基线与读规范**：标准/重型流程首步调 `swarm(action="title", title="<需求短名>")`。核清「本地 `HEAD` vs 目标基准 `origin/<target-branch>` vs 关联未上线分支」，将锁定的 `<target-ref>@<commit>` 写入 `STATE.md` 与 `baseline.md` 首行（后续 Phase 0～4 全程统一按该 commit 实核，工作区落后时用 `git show` / `git grep <target-ref>`，禁基准漂移）；目标仓存在 `docs/arch-rules/INDEX.md` 时先读索引并按需加载命中域规则。长 PRD 或多篇文档派短命 `intake` 落 `prd-digest.md`，用完即 `kill`。
2. **需求级现状、真实量级与自动定档**：派 `researcher`（`/gpt`）只读调研代码、核心表/接口、既有调用方与线上数据量级，在 `baseline.md` 首部显式锁定 **《真实流量与风险锚点》**（日常/峰值单量与可接受人工兜底边界），落盘 `baseline.md` 并回报半页 **《现状基线卡》**（关键能力标 `现网已核（源码锚点）` / `本期新增` / `待证`），同时**显式声明本需求自动命中的档位（轻量 / 标准 / 重型分卷及初步拆卷边界）**。（*架构选型落点后的全旁路/装配/框架版本定向排雷放到 Phase 2→3，不在未选型前盲扫。*）

### Phase 1｜对齐业务全景与底线边界（**人工触发，禁自动调用 `grilling`**）
1. **停下提醒触发**：Phase 0 完毕后提醒用户按需调用 `/grill-me`（`grilling`），等待触发。
2. **双引擎并行澄清**：用户触发后，后台异步派发 `griller-gpt`（传 `prd-digest.md` + `baseline.md`，明细落 `grill-gpt.md`），主控当轮同步走 1 个具象角色的 Before → After 全景并抛首轮边界题；`griller-gpt` 交卷后去重并过滤可自查事实，净新增盲区标 `[GPT 补充]` 并入下轮 frontier，随拍板 `--resume` 推进。
3. **提问纪律与冻结 `decisions.md`**：按 `grilling` 每轮抛整个 frontier（≤3～5 题），但**单题严格只锁 1 个决策点（禁一题夹带多子问防漏答）**；可查事实外派 `researcher` 代答；**全部问题与拍板单直接用纯文本输出，严禁调用 `ask_question` 弹窗组件**。收敛后将完整确认结论（业务不变量、本期范围与不做项、接受的风险与重开条件、未决项及是否阻塞编码）落盘 **`decisions.md`**，并向用户输出 ≤10 行 **《拍板总账》**（显式标 `[已明示]` / `[沿用默认推荐]` / `[待产品确认]`）。**凡用户中途修正总账条款，须刷新 `decisions.md` 与《拍板总账》并等用户明确确认后才进 Phase 2（禁抢跑盲出）**，确认后按授权回写 PRD 末章。

### Phase 2｜架构骨架、整链最小方案对照、拍板定型与定向排雷（`codebase-design` + `/gpt` + `designer-agy`）
**第一性原理与零兼容债优先**：先退回本质求最干净终态（单一事实源、清晰边界、高性能热路径），优先推荐 0 兼容债方案，同时以真实风险为准不造无消费方的抽象层；重型需求在本阶段首步明确分卷边界。
1. **高杠杆模块盲出（按需，限 1～2 争议模块）**：将同一约束并行发给 `/gpt`（`draft-gpt.md`，侧重一致性/并发/性能）与 `designer-agy`（`draft-agy.md`，侧重极简深模块与长期维护性）互不可见盲出；有明显分叉时至多 1 轮互评。
2. **整链最小方案对照与删检**：主控融合底稿后，由 `designer-agy` 在常规零件删检外，针对最复杂 1～2 条主链独立完成 **《整链最小方案对照》**——并列对比「当前推荐方案 vs 仅守业务底线的最小可行方案」（必须列出：各自引入的持久状态与跨服务协调、用户需让步的业务能力，**先证明整套复杂度值得购买，再锁定架构**），完成后**立即 `kill designer-agy`**。
3. **呈交拍板与三道硬门禁**：向用户呈交可 2～3 分钟拍板的 3 块内容（① 通俗 **《架构骨架导读》**，大改/拆批须刷新并等听懂确认；② **《新增重资产账单》** 含整链最小方案对照结论；③ **《关键技术决策拍板单》** 按 `A（推荐）`/`B` + 收益与代价），并确保全部通过三道硬门禁：
   - **门禁 A（目标分支实证）**：复用能力、注解与内部实现均按锁定 commit 实核源码，禁凭方法名猜行为。
   - **门禁 B（风险分级与账实底线）**：守住不算错钱、不改错状态、不撕裂第三方外部账实一致；极低概率异常优先「守底线 + 告警人工兜底」。
   - **门禁 C（有罪推定删检与逆向回查）**：新增资产须证明既有结构无法替代并核查存量单漏查；删改字段或语义须反查下游读方与告警。
4. **冻结 `architecture.md` + 拍板落点定向排雷（Pre-Impl Verification，动笔前强制关卡）**：用户拍板后将锁定骨架、分卷边界、核心不变量与选型理由落盘 **`architecture.md`**（同步更新 `decisions.md` 与 `STATE.md`）。若涉及改动老表/老索引、新建 App/共享模块依赖或关键中间件保障语义，**进入 Phase 3 前必须派 `researcher` 拿已锁定清单对照 `design-doc-impl/references/high-risk-checks.md` 做一轮精准定向排雷**（全仓集合/表级读写与清理 Job、POM 传递依赖与 starter `spring.factories`、锁定版本框架/中间件真实源码语义），独立落盘极简硬雷清单 **`pre-impl-hazards.md`** 供 Phase 3 逐条消解、Phase 4 逐条验收（若排雷发现足以推翻选型的硬雷，先回用户微调拍板再进 Phase 3）。

### Phase 3｜SSOT 技术实施方案（**人工触发，禁自动调用 `design-doc-impl`**）
1. **停下提醒触发**：Phase 2 拍板与定向排雷完毕后提醒用户按需调用 `/design-doc-impl <目标文档链接>`（重型分卷按卷逐一触发），等待触发。
2. **干净隔离执行**：Swarm 模式**干净新开 `impl-writer`（严禁 `fork` 脏会话）**，仅传入冻结的 `prd-digest.md` + `baseline.md` + `pre-impl-hazards.md` + `decisions.md` + `architecture.md`，严格按 `design-doc-impl` 落盘 `impl.md`（必须逐条消解 `pre-impl-hazards.md`）、自查高危清单（跳过其内置独立子代理复核，统一交 Phase 4 双审）、写飞书回读，仅回传 ≤15 行摘要并 `waiting` 休眠（无 Swarm/快车道主控亲写）。存在阻塞编码的未核实事实时状态必须为 `待拍板`。

### Phase 4｜异构双审、复杂度硬熔断与绿灯封板（**实施稿落盘后自动触发**）
1. **R1 异构双审（共同兜底 + 各自加码，最大化捕 Bug 率）**：Phase 3 落盘后自动并行派发全新 `/gpt`（`reviewer-gpt`，标准/重型默认 **`--effort high`**）与干净新开 Swarm worker（`reviewer-agy`，严禁 `fork`；无 Swarm 走 `/agy`），双方均传 `baseline.md` + **`pre-impl-hazards.md`** + **`decisions.md`** + `impl.md`（`reviewer-agy` 另传 `prd-digest.md` + `architecture.md` 防主控抄漏需求；重型分卷 Part B 另传 `part-a/impl.md`；详报落 `review-gpt.md` / `review-agy.md`，回报 ≤20 行摘要）：
   - **双方共同兜底**：均按锁定 commit 逐行核对真实源码、`pre-impl-hazards.md` 消解情况与资金/状态/并发/启动硬 Bug（每条附 `初态 → 事件序 → 错误结果 → 源码锚点`），保留真双盲交叉捕漏能力。
   - **各自加码**：`reviewer-gpt` 重点加码依赖传递与自动配置、本机 `.m2` 锁定版本框架 jar 源码及多步并发交错反例（防太松）；`reviewer-agy` 重点加码对照 `prd-digest.md`/`decisions.md` 核查需求覆盖、核心资金/状态链的跨章节端到端可执行性推演（数据可得性、状态转移与异步副作用闭环）、`docs/arch-rules/` 合规，以及**瘦身与过紧审计（防太紧：标出正文里写死局部代码配方、非资金链路过度加锁/Lua 或可降级到 `1.3` 的过细条款，要求删减或降级）**。
   - **风险定级纪律**：按序裁定——① 是否违背资金/权益/不可逆状态底线 → ② 是否仅依赖正常行为或系统承诺的重试行为 → ③ 是否具备可验证检测、止损与人工恢复能力 → ④ 最后结合 `baseline.md` 真实量级决定修复成本。**硬规则：时序步骤数 ≠ 独立异常数，禁止凭步骤长或未经验证的低概率直接放过硬不变量违约**；确属多独立极端异常叠加的理论反例标 `[低概率理论边界]` 归 P2，修复建议优先收紧前提/简机制/告警人工兜底。
2. **第一性原理裁决、复杂度硬熔断与按链重整**：
   - **复杂度硬熔断（反“补丁套补丁”）**：同一子机制在 R1 出现 **≥3 条去重独立 P0/P1** 时强制重评整链复杂度；**凡修复须新增独立持久状态 / 跨服务协调 / 新下游 RPC / 墓碑，或为非资金链路引入多态锁/Lua、为极低频迟到交错在主链引入跨表历史回溯（如运行时读审计表），或机制间产生不可局部消解的冲突，立即触发熔断——禁止直接 `@impl-writer` 叠补丁**。主控暂停 Phase 4，向用户呈交降维替代方案（收紧业务前提 / 简化履约路径 / 降级人工核销），用户拍板后先同步刷新受影响冻结文件再改稿（因熔断重构方案时允许重置 1 次 R1 计数，全流程至多重置 1 次）。
   - **实证与按链路整体重整**：主控或作者新添任何源码级守卫前须 `git show <target-ref>:...` 实核内部实现；唤醒 `@impl-writer`（若发生架构大改或熔断则 `kill` 旧实例换干净新开）**按端到端主链分组整体重整**（禁按零散缺陷号打局部补丁，**更严禁为求过审把审官的局部代码配方原样抄进 `§4/§5` 正文或塞回 `1.1` 摘要，须抽象翻译为契约/不变量或收口 `1.3` 避坑线索**）；凡引入或改动硬约束，须反推 6 个交叉面（正常 / 异常重试 / 人工补偿 / 对账 / 异构通道与运行域 / 底层序列化与消费端）并在 `impl.md` 落可核验契约。
3. **高标准防锚定复审、统一封板红线与硬止损**：
   - **内化深度复审（杜绝放水）**：凡改稿动了硬契约（表/索引、状态流转、锁/事务、限额、装配排除、RPC 签名、重资产或新增守卫），**R2 必须干净新开双审（`reviewer-gpt` 保持 `--effort high`、`reviewer-agy` 干净新开，禁止偷懒 `--resume low` 打勾）**，并必传上轮 `review-*.md` + 裁决结论 + 本轮改稿 diff；仅纯文案或单点常量修正时才允许 `--resume` 速核。**定域纪律**：R2 主核「R1 未闭项闭合 + 本次改动无新确定性 P0/高危 P1」，**偶遇 R1 漏网的确定性真 P0 仍须上报**，仅禁止发散极端理论场景与追 P2。
   - **统一封板红线（严禁带病放行）**：允许封板与编码交接 = **`累计未关闭 P0/高危 P1 == 0` 且 `阻塞编码未决项（待拍板）== 0` 且 `decisions.md 硬约束全覆盖` 且 `最新硬契约已完成复验`**。若 R2 仍检出确定性 P0/高危 P1 并修改了硬契约，改完后必须补跑最后 1 轮极窄定域复验（R3，仅核本次改动链条）。**成本硬止损**：全流程最多 `R1 + R2 + 必要时 R3`；**R3 是成本上限而非质量豁免**，达上限仍不满足封板红线时停止审查并上报用户决断（收范围或重整架构），不静默放行；封板后常驻 worker 保持 `waiting` 休眠。

### Phase 5｜生成评审稿、打磨联动与结项清场（**人工触发，禁自动调用 `design-doc-spec`**）
1. **停下提醒触发**：Phase 4 满足封板红线后提醒用户按需调用 `/design-doc-spec <目标评审稿链接>`（或直接回复“结项”进编码交接）。
2. **干净外派与防漂移联动**：用户触发后干净新开 `spec-writer`（严禁 `fork`），仅传封板 SSOT + PRD + 目标评审稿链接 + 1～2 条评审重点，按 `design-doc-spec` 全程交付并保留 `.excalidraw.json` 至 `/tmp/p2d-<id>/diagrams/`，回报 ≤15 行摘要并 `waiting` 休眠。评审打磨期用户仅改措辞/配图时直接 `@spec-writer`；**若改动了已封板硬契约，须先同步更新 `decisions.md` 与 SSOT（`@impl-writer`），对受影响链路补做 1 轮极窄定域复验，再刷新评审稿**。
3. **结项交付**：给出可直接粘贴到新窗口 `/orchestrator` 的编码交接摘要（实施稿链接、锁定 commit、首批次切入点；若为重型分卷标明依赖顺序）；待用户确认结项/进入编码后，一次性 `kill` 全部常驻 Swarm worker 并按需清理 `/tmp/p2d-<id>/`。
