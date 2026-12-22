"""
MICA Agent Cluster - 集群管理器
核心入口，管理所有Agent的生命周期和任务协调
"""

from typing import Any, Dict, List, Optional, Type
import logging
import asyncio

from .core.message import Task, Message, MessageType, WorkType, TaskComplexity
from .core.message_bus import MessageBus, get_message_bus, MessagePriority
from .router import Router, RouteDecision
from .agents.base import BaseAgent, EnablingAgent, AgentConfig
from .agents.workers import LighthouseKeeper, Magician, Craftsman, SuperHero
from .agents.enabling import (
    Planner, Sister, Butler, Coach, Scribe,
    Guide, Evangelist, Operator, Ambassador,
    Representative, ExperienceArtist, Critic
)


class AgentRegistry:
    """Agent注册表"""
    
    def __init__(self):
        self._agents: Dict[str, BaseAgent] = {}
        self._agent_classes: Dict[str, Type[BaseAgent]] = {
            # 四种主力工作角色
            "lighthouse": LighthouseKeeper,
            "magician": Magician,
            "craftsman": Craftsman,
            "superhero": SuperHero,
            # 赋能角色
            "planner": Planner,
            "sister": Sister,
            "butler": Butler,
            "coach": Coach,
            "scribe": Scribe,
            "guide": Guide,
            "evangelist": Evangelist,
            "operator": Operator,
            "ambassador": Ambassador,
            "representative": Representative,
            "experience_artist": ExperienceArtist,
            "critic": Critic,
        }
    
    def register(self, agent: BaseAgent) -> None:
        self._agents[agent.id] = agent
        
    def get(self, agent_id: str) -> Optional[BaseAgent]:
        return self._agents.get(agent_id)
    
    def get_by_type(self, agent_type: str) -> Optional[BaseAgent]:
        """通过类型ID获取Agent实例（延迟创建）"""
        agent = self.get(agent_type)
        if agent is None:
            agent_class = self._agent_classes.get(agent_type)
            if agent_class:
                agent = agent_class()
                self.register(agent)
        return agent
    
    def list_all(self) -> List[BaseAgent]:
        return list(self._agents.values())
    
    def get_capabilities(self) -> List[Dict[str, Any]]:
        return [agent.get_capabilities() for agent in self._agents.values()]


class ExecutionContext:
    """任务执行上下文"""
    
    def __init__(self, task: Task, decision: RouteDecision):
        self.task = task
        self.decision = decision
        self.primary_result: Any = None
        self.enabling_results: Dict[str, Any] = {}
        self.messages: List[Message] = []
        self.status = "initialized"
        self.errors: List[str] = []
        
    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task.id,
            "task_description": self.task.description,
            "status": self.status,
            "primary_agent": self.decision.primary_agent,
            "primary_result": self.primary_result,
            "enabling_results": self.enabling_results,
            "supporting_agents": self.decision.supporting_agents,
            "enabling_agents": self.decision.enabling_agents,
            "complexity": self.decision.complexity.name,
            "work_type": self.decision.work_type.value,
            "errors": self.errors
        }


class ClusterManager:
    """
    MICA Agent Cluster Manager - 集群管理器
    
    这是整个框架的核心入口点。
    负责：
    1. 管理所有Agent
    2. 接收用户请求
    3. 通过Router决策
    4. 协调执行
    5. 返回结果
    """
    
    def __init__(self):
        self.logger = logging.getLogger("cluster_manager")
        self.router = Router()
        self.message_bus = get_message_bus()
        self.registry = AgentRegistry()
        self.execution_history: List[ExecutionContext] = []
        
        # 初始化并注册所有Agent
        self._initialize_agents()
    
    def _initialize_agents(self) -> None:
        """初始化所有Agent"""
        # 主力工作角色
        self.registry.register(LighthouseKeeper())
        self.registry.register(Magician())
        self.registry.register(Craftsman())
        self.registry.register(SuperHero())
        
        # 赋能角色
        self.registry.register(Planner())
        self.registry.register(Sister())
        self.registry.register(Butler())
        self.registry.register(Coach())
        self.registry.register(Scribe())
        self.registry.register(Guide())
        self.registry.register(Evangelist())
        self.registry.register(Operator())
        self.registry.register(Ambassador())
        self.registry.register(Representative())
        self.registry.register(ExperienceArtist())
        self.registry.register(Critic())
        
        self.logger.info(f"已初始化 {len(self.registry.list_all())} 个Agent")
    
    async def execute(self, request: str) -> Dict[str, Any]:
        """
        执行用户请求的入口方法
        
        Args:
            request: 用户的自然语言请求
            
        Returns:
            执行结果字典
        """
        self.logger.info(f"收到请求: {request[:50]}...")
        
        # 1. 创建任务
        task = Task(original_request=request, description=request)
        
        # 2. 路由决策
        decision = self.router.route(request)
        task.complexity = decision.complexity
        task.work_type = decision.work_type
        
        # 3. 创建执行上下文
        context = ExecutionContext(task, decision)
        
        try:
            # 4. 执行赋能角色（如需要）
            if decision.enabling_agents:
                await self._execute_enabling_agents(context)
            
            # 5. 执行主Agent
            await self._execute_primary_agent(context)
            
            # 6. 整理结果
            context.status = "completed"
            result = context.to_dict()
            result["success"] = True
            
        except Exception as e:
            self.logger.error(f"执行出错: {e}")
            context.status = "failed"
            context.errors.append(str(e))
            result = context.to_dict()
            result["success"] = False
            result["error"] = str(e)
        
        # 7. 记录执行历史
        self.execution_history.append(context)
        
        return result
    
    async def _execute_enabling_agents(self, context: ExecutionContext) -> None:
        """执行赋能角色"""
        self.logger.info(f"启动赋能角色: {context.decision.enabling_agents}")
        
        for agent_id in context.decision.enabling_agents:
            agent = self.registry.get_by_type(agent_id)
            if agent is None:
                self.logger.warning(f"未找到赋能Agent: {agent_id}")
                continue
            
            if isinstance(agent, EnablingAgent):
                # 构建赋能上下文
                enable_context = {
                    "task_description": context.task.description,
                    "task_id": context.task.id,
                    "primary_agent": context.decision.primary_agent,
                    "complexity": context.decision.complexity.name,
                    "work_type": context.decision.work_type.value
                }
                
                # 根据不同赋能类型调用
                if agent_id == "planner":
                    result = await agent.enable(
                        context.decision.primary_agent,
                        "plan",
                        enable_context
                    )
                elif agent_id == "critic":
                    result = await agent.enable(context.decision.primary_agent, "review", enable_context)
                elif agent_id == "coach":
                    result = await agent.enable(
                        context.decision.primary_agent,
                        "focus",
                        {"current_task": context.task.description}
                    )
                elif agent_id == "scribe":
                    result = await agent.enable(
                        context.decision.primary_agent,
                        "record",
                        {"content": context.task.description, "type": "task"}
                    )
                elif agent_id == "sister":
                    result = await agent.enable(
                        context.decision.primary_agent,
                        "wisdom",
                        {"topic": "工作", "situation": context.task.description}
                    )
                else:
                    result = await agent.enable(
                        context.decision.primary_agent,
                        "support",
                        enable_context
                    )
                
                context.enabling_results[agent_id] = result
    
    async def _execute_primary_agent(self, context: ExecutionContext) -> None:
        """执行主Agent"""
        agent_id = context.decision.primary_agent
        agent = self.registry.get_by_type(agent_id)
        
        if agent is None:
            raise ValueError(f"未找到主Agent: {agent_id}")
        
        self.logger.info(f"执行主Agent: {agent.name}")
        
        # 主Agent思考（性格驱动）
        think_result = await agent.think({
            "task_description": context.task.description,
            "complexity": context.decision.complexity.name,
            "work_type": context.decision.work_type.value
        })
        
        # 检查是否需要委派（复杂任务 + Agent可委派）
        if (context.decision.complexity.value >= TaskComplexity.COMPLEX.value 
            and agent.can_delegate):
            result = await self._execute_with_delegation(context, agent)
        else:
            result = await agent.process_task(context.task)
        
        # 用性格风格表达结果
        if hasattr(result, 'get') and isinstance(result, dict):
            result['agent_personality'] = {
                "approach": think_result.get("approach", ""),
                "signature": agent.speak("")  # 获取性格表达特征
            }
        
        context.primary_result = result
        context.think_result = think_result
    
    async def _execute_with_delegation(self, context: ExecutionContext, 
                                        primary_agent: BaseAgent) -> Dict[str, Any]:
        """委派模式：主Agent分解任务，协调多个Agent协作"""
        task_desc = context.task.description
        self.logger.info(f"{primary_agent.name} 开始委派协调模式")
        
        # 主Agent分解任务
        if hasattr(primary_agent, '_break_down_development'):
            sub_task_descs = primary_agent._break_down_development(task_desc)
        else:
            sub_task_descs = [task_desc]  # 无法分解则自己处理
        
        sub_results = {}
        
        # 分配子任务（根据类型选择不同Agent）
        agent_pool = {
            "craftsman": "craftsman",  # 建设任务
            "lighthouse": "lighthouse",  # 运维任务
            "magician": "magician",  # 创新任务
        }
        
        for i, sub_desc in enumerate(sub_task_descs):
            # 轮流使用不同Agent实现"协作"
            assigned_agent_id = list(agent_pool.values())[i % len(agent_pool)]
            sub_agent = self.registry.get_by_type(assigned_agent_id)
            
            if sub_agent:
                self.logger.info(f"  -> 子任务{i+1} 分配给 {sub_agent.name}")
                sub_task = Task(original_request=sub_desc)
                sub_task.complexity = TaskComplexity.SIMPLE
                sub_result = await sub_agent.process_task(sub_task)
                sub_results[f"sub_task_{i+1}"] = {
                    "assigned_to": assigned_agent_id,
                    "agent_name": sub_agent.name,
                    "result": sub_result
                }
        
        # 主Agent汇总
        return {
            "status": "completed",
            "delegation_mode": True,
            "primary_agent": primary_agent.id,
            "sub_tasks_completed": len(sub_results),
            "sub_results": sub_results,
            "synthesis": f"由 {primary_agent.name} 协调完成 {len(sub_results)} 个子任务"
        }
    
    async def explain(self, request: str) -> str:
        """解释如何处理请求（不实际执行）"""
        decision = self.router.route(request)
        return self.router.explain_route(decision)
    
    def get_agent_status(self) -> List[Dict[str, Any]]:
        """获取所有Agent状态"""
        return self.registry.get_capabilities()
    
    def get_history(self) -> List[Dict[str, Any]]:
        """获取执行历史"""
        return [ctx.to_dict() for ctx in self.execution_history]
    
    def reset(self) -> None:
        """重置集群状态"""
        self.execution_history.clear()
        self.logger.info("集群状态已重置")
