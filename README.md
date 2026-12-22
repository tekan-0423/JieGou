# MICA Agent Cluster Framework

基于MICA模型的智能Agent集群框架。

关于个人如何选择 Skills、委托临时顾问并保留最终判断权，请阅读 [AI 解构 · 个人 Agent 的组织方式](AI-JieGou.md)。

## 概念

### MICA工作类型模型

| 类型 | 名称 | 描述 | 主力Agent |
|------|------|------|----------|
| M | Maintenance | 维护型 - 系统监控与维护 | 守灯人 |
| I | Innovation | 创新型 - 创意生成与问题解决 | 魔术师 |
| C | Construction | 建设型 - 系统构建与开发 | 匠人 |
| A | Action | 响应型 - 快速响应与执行 | 超级英雄 |

### Agent角色

**主力工作角色（4个）：**
- 守灯人 (Lighthouse) - M型，稳定守护
- 魔术师 (Magician) - I型，创新突破
- 匠人 (Craftsman) - C型，精益构建
- 超级英雄 (SuperHero) - A型，即时响应

**赋能角色（12个）：**
- 策划人 (Planner) - 计划与协调
- 知心大姐 (Sister) - 情感支持
- 管家 (Butler) - 资源与环境
- 教练 (Coach) - 引导专注
- 书记员 (Scribe) - 记录文档
- 指导 (Guide) - 方向指引
- 布道者 (Evangelist) - 愿景传播
- 组织运营师 (Operator) - 流程优化
- 团队大使 (Ambassador) - 对外联络
- 课代表 (Representative) - 信息传递
- 体验艺术师 (ExperienceArtist) - 体验优化
- 诤言者 (Critic) - 审视共识，提出有证据、可核实的质疑

### 诤言者（`critic`）

诤言者属于「与赋能有关的个体模式」。四类主力角色仍对结果负责。诤言者在团队形成共识时独立核对前提、证据和承诺边界，在反证充分时撤回质疑。它不替作者修改原文或决定是否批准。

例如，方案写道「我方确保月底上线」，而上线审批权在客户手中。诤言者可以追问「若客户未能按时审批，我方承诺的是完成送审还是实际切换？」若合同已经说明顺延条件，应据此收回或缩小质疑。

- **本地集群和 CLI** 按「诤言」「审稿」「挑刺」「质疑」等关键词启用。规则根据原文中的数字、假设和承诺返回行号、短引和追问。未命中规则不代表审查通过。
- **模型审查** 使用服务端 `POST /chat`，在 `agents` 中指定 `critic`。将原始要求和待审材料放入本次 `message`，诤言者不接收 `context` 中的历史讨论。服务端需通过环境变量 `MINIMAX_API_KEY` 配置凭据。该接口会将指定材料发送至 MiniMax。

## 快速开始

```python
import asyncio
from mica_agent_cluster import ClusterManager


async def main():
    cluster = ClusterManager()
    # 查看路由决策，不执行任务
    print(await cluster.explain("请诤言者审查方案"))

    # 本地规则只提供问题，由主力角色判断如何处理
    result = await cluster.execute("请诤言者审稿：只要系统上线，效率就能提升30%。")
    print(result["enabling_results"]["critic"]["questions"])


asyncio.run(main())
```

## 架构

```
User Request
     ↓
   Router ← 评估复杂度 + 工作类型
     ↓
RouteDecision {primary_agent, enabling_agents}
     ↓
ClusterManager.execute()
     ↓
├── 赋能角色执行（如需要）
└── 主Agent执行
     ↓
  Result
```

## 目录结构

```
src/mica_agent_cluster/
├── core/
│   └── message.py      # 消息和任务类型定义
├── agents/
│   ├── base.py         # Agent基类
│   ├── workers.py       # 四种主力Agent
│   └── enabling.py      # 12种赋能Agent
├── router/
│   └── router.py       # 中央路由器
└── cluster.py          # 集群管理器
```

## 迭代记录

### 迭代7 （当前）
- 新增诤言者，共 4 个主力角色、12 个赋能角色。支持本地规则质询和模型审查。

### 迭代6 ✅
- CLI交互入口（交互模式 + 批处理模式）
- 支持 explain/status/history 命令

### 迭代5 ✅
- pytest测试框架搭建（21个测试用例，覆盖Router/ClusterManager/Agent/MessageBus）
- 所有测试通过 ✅

### 迭代4 ✅
- 多Agent协作委派机制（COMPLEX+任务触发，子任务分配给多个Agent）
- 复杂度评估修复（去掉歧义词"系统"，从高到低遍历找最高分）
- ClusterManager._execute_with_delegation实现（分解-分配-汇总模式）

### 迭代3 ✅
- Router关键词匹配逻辑重构（M>C>I>A优先级，阈值>=1）
- Agent性格系统集成到执行流程（speak/think方法被调用）
- 支持赋能角色触达机制完善

### 迭代2 ✅
- 15个Agent完整定义（4主力+11赋能）
- Agent性格画像系统（PersonalityProfile + signature_phrases）
- MessageBus异步通信机制完善

### 迭代1 ✅
- 核心架构搭建完成
- Router雏形实现
- ClusterManager协调机制

### 待优化
- [ ] 任务复杂度评估算法（当前基于关键词，可改为语义）
- [ ] Agent协作流程（多Agent如何真正协作而非顺序执行） ← 迭代4已部分实现
- [ ] process_task实现（当前返回mock数据，需接入实际LLM）
- [ ] CLI/Web入口
