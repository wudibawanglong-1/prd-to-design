<div align="center">

# prd-to-design

**对抗式多 Agent 需求澄清与技术方案设计套件：把混乱的 PRD 转化为经过双审封板的 AI 实施方案（`impl`）与 3 秒看懂的人类评审稿（`spec`），内置「复杂度硬熔断器」。**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/wudibawanglong-1/prd-to-design/actions/workflows/ci.yml/badge.svg)](https://github.com/wudibawanglong-1/prd-to-design/actions/workflows/ci.yml)

[English](README.md) | **简体中文** | [完整研发工作流](https://github.com/wudibawanglong-1/agent-dev-workflow) | [后段编排执行：agent-orchestrator](https://github.com/wudibawanglong-1/agent-orchestrator)

</div>

---

## 为什么做 `prd-to-design`？

在复杂后端业务里直接让 AI “读 PRD → 写方案”，几乎必然踩 4 个坑：
1. **默认过度设计**：不先锚定真实日均流量与人工兜底容忍度，动辄给万分之一边界加新表、双写、灰度开关和分布式锁；
2. **废案回魂与自审盲区**：在同一个聊乱的窗口里写方案和审方案，已被否决的旧思路不断回流，作者永远看不到自己的盲区；
3. **补丁叠补丁膨胀**：Review 发现问题就加锁、加补偿、加状态，把 90KB 方案越修越肿到 250KB；
4. **一份文档两头不讨好**：AI 编码需要锁死契约与不变量（但不该写死私有方法拆分），而产品/测试/架构评审需要 30 分钟顺畅讲透的直白业务主线。

### 实战硬数据
- 15 天 6 代实战演进，将主控峰值上下文砍掉 **62%**（`510k → 191k`，0 压缩），独立双模型盲审评分从 **7.4 提升至 8.8 / 10**。
- **全程对业务代码仓严格只读**，把 P0 级架构与中间件暗坑全部消灭在写第一行代码之前。

---

## 6 大核心机制（零框架、纯便携 Agent Skill）

1. **冻结文件总线（`/tmp/p2d-<id>/`）+ 严禁 `fork` 干净隔离**：所有阶段交接只认冻结文件（`STATE.md`、`prd-digest.md`、`baseline.md`、`decisions.md`、`architecture.md`、`pre-impl-hazards.md`）；`designer` 拍板即杀，下游作者与双审专家严禁 `fork` 历史。
2. **Phase 2 盲出竞争方案 + 整链最小方案对照**：双模型盲写竞争方案（禁泄公共板），锁架构前必须对照「仅守业务不变量的最小基线」列重资产账单——**先证明复杂度值得买**。
3. **后置定向排雷（`pre-impl-hazards.md`）**：不盲扫全仓，架构锁定后对照 `high-risk-checks.md` 定向核查表级反查、自动装配、锁定版本中间件源码语义。
4. **非对称双审 + 复杂度硬熔断器**：审稿人 A 专防「太松（漏 Bug/并发）」，审稿人 B 专防「太紧（过度加锁/膨胀）」；R1 同子机制 ≥3 条独立 P0/P1 或修复需要加持久化状态/跨服务协调时，**直接熔断禁止叠补丁**，退回降维。
5. **AI 实施稿（`impl`）≠ 人看评审稿（`spec`）**：单一试金石——「AI 偏离会出功能/数据/并发/兼容 Bug 才锁死，代码风格留白」；评审稿强制「唯一正名 ← 禁用别名」表与 4 类黑话禁令。
6. **轻 / 标准 / 重型分卷三档自适应**：小需求快车道零仪式感，跨服务重型需求自动拆 Part A / Part B 并强制跨卷契约验证。

---

## 快速安装

```bash
git clone https://github.com/wudibawanglong-1/prd-to-design.git
cd prd-to-design
./install.sh                      # 默认软链至 ~/.agents/skills（可传 ~/.claude/skills 或 ~/.codex/skills）
```

在对话框调用：`/prd-to-design <PRD 链接或需求描述>`。封板后的 `impl.md` 可直接无缝交接给 [`agent-orchestrator`](https://github.com/wudibawanglong-1/agent-orchestrator) 进入多 Agent 编码落地。
