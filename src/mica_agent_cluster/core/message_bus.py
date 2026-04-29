"""
Message Bus - Agent间消息通信中枢
实现Agent之间的异步消息传递和事件订阅
"""

from typing import Any, Callable, Dict, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import logging
from datetime import datetime
import uuid


class MessagePriority(Enum):
    """消息优先级"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


@dataclass
class Envelope:
    """消息信封"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender: str = ""
    recipients: Set[str] = field(default_factory=set)  # 空=广播
    topic: str = ""
    content: Any = None
    priority: MessagePriority = MessagePriority.NORMAL
    timestamp: datetime = field(default_factory=datetime.now)
    reply_to: str = ""
    correlation_id: str = ""  # 用于关联相关消息
    
    def is_broadcast(self) -> bool:
        return len(self.recipients) == 0


class Subscription:
    """订阅记录"""
    def __init__(self, subscriber: str, topic: str, callback: Callable):
        self.subscriber = subscriber
        self.topic = topic
        self.callback = callback
        self.active = True


class MessageBus:
    """
    消息总线 - Agent间通信的核心
    
    支持：
    - 发布/订阅模式
    - 点对点消息
    - 广播消息
    - 消息优先级
    - 消息追踪
    """
    
    def __init__(self):
        self.logger = logging.getLogger("message_bus")
        self._subscriptions: Dict[str, List[Subscription]] = {}  # topic -> subscriptions
        self._inbox: Dict[str, List[Envelope]] = {}  # agent_id -> messages
        self._outbox: List[Envelope] = []
        self._delivery_queue: asyncio.Queue = asyncio.Queue()
        self._running = False
        self._delivery_task: Optional[asyncio.Task] = None
        
        # 统计
        self._stats = {
            "messages_sent": 0,
            "messages_delivered": 0,
            "broadcasts": 0,
            "topics": set()
        }
    
    async def start(self):
        """启动消息总线"""
        self._running = True
        self._delivery_task = asyncio.create_task(self._delivery_loop())
        self.logger.info("消息总线已启动")
    
    async def stop(self):
        """停止消息总线"""
        self._running = False
        if self._delivery_task:
            self._delivery_task.cancel()
        self.logger.info("消息总线已停止")
    
    async def _delivery_loop(self):
        """消息投递循环"""
        while self._running:
            try:
                envelope = await asyncio.wait_for(
                    self._delivery_queue.get(), 
                    timeout=1.0
                )
                await self._deliver(envelope)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                self.logger.error(f"消息投递错误: {e}")
    
    async def _deliver(self, envelope: Envelope):
        """投递消息"""
        self._stats["messages_sent"] += 1
        
        if envelope.is_broadcast():
            self._stats["broadcasts"] += 1
            # 广播给所有订阅者
            subscribers = self._subscriptions.get(envelope.topic, [])
            for sub in subscribers:
                if sub.active:
                    await self._queue_message(sub.subscriber, envelope)
                    self._stats["messages_delivered"] += 1
        else:
            # 点对点投递
            for recipient in envelope.recipients:
                self._queue_message(recipient, envelope)
                self._stats["messages_delivered"] += 1
    
    def _queue_message(self, recipient: str, envelope: Envelope):
        """将消息放入收件箱"""
        if recipient not in self._inbox:
            self._inbox[recipient] = []
        self._inbox[recipient].append(envelope)
    
    # ========== 公开API ==========
    
    def subscribe(self, agent_id: str, topic: str, callback: Callable) -> str:
        """
        订阅主题
        
        Returns:
            subscription_id
        """
        sub = Subscription(agent_id, topic, callback)
        if topic not in self._subscriptions:
            self._subscriptions[topic] = []
        self._subscriptions[topic].append(sub)
        self._stats["topics"].add(topic)
        self.logger.debug(f"Agent {agent_id} 订阅主题 {topic}")
        return sub
    
    def unsubscribe(self, agent_id: str, topic: str):
        """取消订阅"""
        if topic in self._subscriptions:
            self._subscriptions[topic] = [
                s for s in self._subscriptions[topic] 
                if s.subscriber != agent_id
            ]
    
    async def publish(self, sender: str, topic: str, content: Any,
                    priority: MessagePriority = MessagePriority.NORMAL,
                    correlation_id: str = "") -> Envelope:
        """
        发布消息（广播）
        
        Returns:
            Envelope with message ID
        """
        envelope = Envelope(
            sender=sender,
            recipients=set(),  # 广播
            topic=topic,
            content=content,
            priority=priority,
            correlation_id=correlation_id
        )
        await self._delivery_queue.put(envelope)
        return envelope
    
    async def send(self, sender: str, recipient: str, content: Any,
                  topic: str = "", priority: MessagePriority = MessagePriority.NORMAL,
                  correlation_id: str = "") -> Envelope:
        """
        发送点对点消息
        
        Returns:
            Envelope with message ID
        """
        envelope = Envelope(
            sender=sender,
            recipients={recipient},
            topic=topic,
            content=content,
            priority=priority,
            correlation_id=correlation_id
        )
        await self._delivery_queue.put(envelope)
        return envelope
    
    async def request(self, sender: str, recipient: str, content: Any,
                    timeout: float = 30.0) -> Envelope:
        """
        发送请求并等待响应（RPC模式）
        
        Returns:
            Response envelope
        """
        correlation_id = str(uuid.uuid4())
        envelope = Envelope(
            sender=sender,
            recipients={recipient},
            topic="rpc_request",
            content=content,
            correlation_id=correlation_id
        )
        
        # 创建响应future
        response_future = asyncio.get_event_loop().create_future()
        self._pending_requests[correlation_id] = response_future
        
        await self._delivery_queue.put(envelope)
        
        try:
            response = await asyncio.wait_for(response_future, timeout=timeout)
            return response
        except asyncio.TimeoutError:
            del self._pending_requests[correlation_id]
            raise TimeoutError(f"请求超时: {recipient}")
    
    def receive(self, agent_id: str) -> List[Envelope]:
        """
        获取收件箱消息（不阻塞）
        
        Returns:
            List of envelopes
        """
        messages = self._inbox.get(agent_id, [])
        self._inbox[agent_id] = []
        return messages
    
    def peek(self, agent_id: str, count: int = 10) -> List[Envelope]:
        """查看消息（不删除）"""
        return self._inbox.get(agent_id, [])[:count]
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            **self._stats,
            "topics_count": len(self._stats["topics"]),
            "subscriptions_count": sum(len(s) for s in self._subscriptions.values()),
            "queued_messages": self._delivery_queue.qsize()
        }


# 全局消息总线实例
_global_bus: Optional[MessageBus] = None


def get_message_bus() -> MessageBus:
    """获取全局消息总线"""
    global _global_bus
    if _global_bus is None:
        _global_bus = MessageBus()
    return _global_bus
