"""
MICA Agent Cluster Framework - Core Message Types
消息总线，所有Agent之间的通信都通过消息传递
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from datetime import datetime
import uuid


class MessageType(Enum):
    """消息类型枚举"""
    # 核心任务消息
    TASK = "task"                    # 任务分配
    RESULT = "result"                # 结果返回
    FEEDBACK = "feedback"            # 反馈
    ERROR = "error"                  # 错误
    
    # 赋能角色消息
    PLAN = "plan"                    # 策划人-计划
    COACH = "coach"                  # 教练-引导
    SUPPORT = "support"              # 管家-支持
    RECORD = "record"                # 书记员-记录
    WISDOM = "wisdom"               # 知心大姐-智慧
    GUIDE = "guide"                  # 指导-指导
    
    # 路由消息
    ROUTE = "route"                  # 路由决策
    REGISTER = "register"             # Agent注册
    HEARTBEAT = "heartbeat"          # 心跳


class TaskComplexity(Enum):
    """任务复杂度等级"""
    TRIVIAL = 1      # 简单任务，只需单一Agent
    SIMPLE = 2       # 简单任务，少量Agent
    MODERATE = 3     # 中等复杂度，需多个Agent协作
    COMPLEX = 4      # 复杂任务，需赋能角色介入
    EPIC = 5         # 超复杂任务，需要多个赋能角色协调


class WorkType(Enum):
    """工作类型（MICA模型）"""
    MAINTENANCE = "M"   # 维护型 - 守灯人
    INNOVATION = "I"   # 创新型 - 魔术师
    CONSTRUCTION = "C"  # 建设型 - 匠人
    ACTION = "A"        # 响应型 - 超级英雄


@dataclass
class Message:
    """统一消息格式"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType = MessageType.TASK
    sender: str = ""              # 发送者Agent ID
    receiver: str = ""             # 接收者Agent ID，""表示广播
    content: Any = None           # 消息内容
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    reply_to: str = ""            # 回复的消息ID
    complexity: TaskComplexity = TaskComplexity.SIMPLE
    work_type: WorkType = WorkType.ACTION
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "type": self.type.value,
            "sender": self.sender,
            "receiver": self.receiver,
            "content": self.content,
            "metadata": self.metadata,
            "timestamp": self.timestamp.isoformat(),
            "reply_to": self.reply_to,
            "complexity": self.complexity.value,
            "work_type": self.work_type.value
        }


@dataclass
class Task:
    """任务描述"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    description: str = ""
    original_request: str = ""    # 用户的原始请求
    assigned_agent: str = ""       # 分配的Agent ID
    supporting_agents: List[str] = field(default_factory=list)  # 辅助Agent列表
    complexity: TaskComplexity = TaskComplexity.SIMPLE
    work_type: WorkType = WorkType.ACTION
    status: str = "pending"       # pending, in_progress, completed, failed
    result: Any = None
    subtasks: List['Task'] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    
    def add_subtask(self, subtask: 'Task'):
        self.subtasks.append(subtask)
