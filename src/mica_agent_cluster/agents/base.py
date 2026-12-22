"""
MICA Agent基类
所有Agent的父类，定义通用接口和行为
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
import uuid
import logging

from ..core.message import Message, MessageType, Task, WorkType, TaskComplexity
from .personality import PersonalityProfile, get_personality_profile


@dataclass
class AgentConfig:
    """Agent配置"""
    id: str = ""
    name: str = ""
    description: str = ""
    work_type: Optional[WorkType] = WorkType.ACTION
    complexity_capacity: int = 3  # 能处理的复杂度等级 1-5
    can_delegate: bool = False   # 能否委派任务给其他Agent
    can_coach: bool = False      # 能否教练其他Agent
    can_support: bool = False    # 能否支持其他Agent
    personality: Dict[str, Any] = field(default_factory=dict)  # 性格特征


class BaseAgent(ABC):
    """
    Agent基类
    
    所有具体的Agent都继承自此类
    """
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.id = config.id or str(uuid.uuid4())[:8]
        self.name = config.name
        self.description = config.description
        self.work_type = config.work_type
        self.complexity_capacity = config.complexity_capacity
        self.can_delegate = config.can_delegate
        self.can_coach = config.can_coach
        self.can_support = config.can_support
        self.personality = config.personality
        
        # 加载性格画像
        self.personality_profile = get_personality_profile(self.id)
        
        self.logger = logging.getLogger(f"agent.{self.name}.{self.id}")
        self.message_queue: List[Message] = []
        self.inbox: List[Message] = []
        self.outbox: List[Message] = []
        self.task_history: List[Task] = []
        self.state: Dict[str, Any] = {}
        
        # 状态
        self.is_active = False
        self.current_task: Optional[Task] = None
        self.energy_level = "high"  # energy: high, medium, low
        
    def get_system_prompt(self) -> str:
        """获取带有性格特征的系统提示词"""
        return self.personality_profile.get_system_prompt(self.name, self.description)
    
    def speak(self, content: str) -> str:
        """
        根据性格特征生成回复
        在回复前后添加符合性格的表达
        """
        # 使用signature phrase作为开头（随机选择一个）
        if self.personality_profile.signature_phrases:
            import random
            prefix = random.choice(self.personality_profile.signature_phrases)
            return f"{prefix}\n\n{content}"
        return content
        
    @abstractmethod
    async def process_task(self, task: Task) -> Any:
        """
        处理任务 - 子类必须实现
        
        Args:
            task: 要处理的任务
            
        Returns:
            任务执行结果
        """
        pass
    
    async def receive_message(self, message: Message) -> None:
        """接收消息"""
        self.inbox.append(message)
        self.logger.debug(f"收到消息: {message.type.value} from {message.sender}")
        
    async def send_message(self, receiver: str, content: Any, 
                          msg_type: MessageType = MessageType.RESULT,
                          metadata: Dict = None) -> Message:
        """发送消息"""
        msg = Message(
            type=msg_type,
            sender=self.id,
            receiver=receiver,
            content=content,
            metadata=metadata or {}
        )
        self.outbox.append(msg)
        self.logger.debug(f"发送消息到 {receiver}: {msg_type.value}")
        return msg
    
    def broadcast(self, content: Any, msg_type: MessageType = MessageType.FEEDBACK,
                  metadata: Dict = None) -> List[Message]:
        """广播消息"""
        msg = Message(
            type=msg_type,
            sender=self.id,
            receiver="",  # 空表示广播
            content=content,
            metadata=metadata or {}
        )
        self.outbox.append(msg)
        return [msg]
    
    async def think(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        思考过程 - Agent根据自身性格对任务进行分析
        
        可被子类重写以实现特定性格的思考方式
        """
        return {
            "understanding": context.get("task_description", ""),
            "approach": self._get_default_approach(),
            "confidence": 0.8,
            "needs_support": False,
            "support_types": []
        }
    
    def _get_default_approach(self) -> str:
        """获取默认处理方式"""
        return f"{self.name}按照标准流程处理任务"
    
    def can_handle(self, task: Task) -> bool:
        """判断是否能处理该任务"""
        # 检查复杂度
        if task.complexity.value > self.complexity_capacity:
            return False
        # 检查工作类型匹配
        if task.work_type != self.work_type and task.work_type != WorkType.ACTION:
            return False
        return True
    
    def needs_support(self, task: Task) -> bool:
        """判断是否需要支持"""
        return task.complexity.value > self.complexity_capacity
    
    def get_prompt(self) -> str:
        """获取Agent的系统提示词"""
        return f"""你是{self.name}，{self.description}

性格特征：
{self._format_personality()}

你的角色类型：{self.work_type.value if self.work_type else "赋能"}型
"""
    
    def _format_personality(self) -> str:
        """格式化性格特征"""
        if not self.personality:
            return "标准工作性格"
        return ", ".join([f"{k}: {v}" for k, v in self.personality.items()])
    
    async def reflect(self, task: Task, result: Any) -> Dict[str, Any]:
        """
        复盘 - 任务完成后的反思
        可被子类重写
        """
        return {
            "task_id": task.id,
            "success": True,
            "result_summary": str(result)[:100],
            "lessons_learned": []
        }
    
    def get_capabilities(self) -> Dict[str, Any]:
        """获取Agent能力描述"""
        return {
            "id": self.id,
            "name": self.name,
            "work_type": self.work_type.value if self.work_type else None,
            "complexity_capacity": self.complexity_capacity,
            "can_delegate": self.can_delegate,
            "can_coach": self.can_coach,
            "can_support": self.can_support
        }


class EnablingAgent(BaseAgent):
    """
    赋能型Agent基类
    不直接执行任务，而是帮助其他Agent更好地工作
    """
    
    def __init__(self, config: AgentConfig):
        super().__init__(config)
        self.target_agents: List[str] = []  # 服务的目标Agent列表
        
    async def process_task(self, task: Task) -> Any:
        """
        赋能型Agent的任务处理
        可能涉及到协调多个工作Agent
        """
        raise NotImplementedError("赋能型Agent不直接处理工作任务")
    
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """
        赋能方法 - 子类实现具体的赋能逻辑
        
        Args:
            target_id: 目标Agent ID
            enable_type: 赋能类型
            context: 上下文信息
        """
        raise NotImplementedError("子类必须实现enable方法")
