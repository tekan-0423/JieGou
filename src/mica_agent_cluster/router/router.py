"""
Central Router - 中央路由器
根据任务特征，决定由哪个Agent处理

核心职责：
1. 评估任务复杂度
2. 判断工作类型(MICA)
3. 选择合适的Agent
4. 协调赋能角色
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
import re
import logging

from ..core.message import Task, WorkType, TaskComplexity, Message, MessageType
from ..agents.base import BaseAgent
from ..agents.workers import LighthouseKeeper, Magician, Craftsman, SuperHero


@dataclass
class RouteDecision:
    """路由决策结果"""
    primary_agent: str          # 主要执行Agent ID
    supporting_agents: List[str] # 辅助Agent列表
    enabling_agents: List[str]  # 赋能Agent列表
    complexity: TaskComplexity  # 评估的复杂度
    work_type: WorkType         # 评估的工作类型
    reasoning: str              # 决策理由
    confidence: float           # 决策置信度 0-1


class Router:
    """
    中央路由器
    
    决策流程：
    1. 解析用户请求
    2. 评估任务复杂度
    3. 判断工作类型
    4. 选择Agent组合
    5. 返回路由决策
    """
    
    def __init__(self):
        self.logger = logging.getLogger("router")
        
        # 工作类型关键词
        self.work_type_keywords = {
            WorkType.MAINTENANCE: [
                "维护", "监控", "检查", "修复", "稳定", "安全",
                "巡检", "保养", "值班", "守护", "保障",
                "maintain", "monitor", "check", "repair", "stable", "security"
            ],
            WorkType.INNOVATION: [
                "创意", "创新", "设计", "发明", "探索", "实验",
                "头脑风暴", "新方案", "突破", "颠覆",
                "creative", "innovate", "design", "explore", "experiment", "new idea"
            ],
            WorkType.CONSTRUCTION: [
                "构建", "开发", "建设", "实现", "搭建", "工程",
                "创建", "编写", "制作", "建造",
                "build", "develop", "construct", "implement", "create", "code"
            ],
            WorkType.ACTION: [
                "立即", "马上", "紧急", "危机", "快速", "立刻",
                "执行", "完成", "响应", "处理",
                "urgent", "immediately", "emergency", "crisis", "quick", "now"
            ]
        }
        
        # 复杂度关键词
        self.complexity_keywords = {
            TaskComplexity.TRIVIAL: ["一个", "简单", "只是", "只要", "easy", "simple", "just"],
            TaskComplexity.SIMPLE: ["基本", "常规", "普通", "standard", "normal", "basic"],
            TaskComplexity.MODERATE: ["需要", "一些", "若干", "several", "some", "moderate"],
            TaskComplexity.COMPLEX: ["复杂", "困难", "挑战", "多个模块", "各种功能", "various", "complex", "difficult", "完整", "全面", "多模块", "多系统"],
            TaskComplexity.EPIC: ["极其", "非常", "大型", "全面", "系统化", "企业级", "整套", "huge", "massive", "comprehensive"]
        }
        
        # 赋能角色触发词
        self.enabling_triggers = {
            "planner": ["计划", "策划", "安排", "规划", "方案", "流程"],
            "sister": ["焦虑", "压力", "迷茫", "困惑", "不知道", "怎么办"],
            "coach": ["专注", "坚持", "动力", "激励", "保持", "加油"],
            "butler": ["准备", "资源", "工具", "环境", "后勤", "障碍"],
            "scribe": ["记录", "文档", "总结", "纪要", "报告", "整理"],
            "guide": ["方向", "指导", "学习", "成长", "路径", "经验"],
            "evangelist": ["愿景", "使命", "改变", "激励", "热情", "信念"],
            "operator": ["协调", "流程", "优化", "KPI", "效率", "监控"],
            "ambassador": ["联络", "谈判", "合作", "关系", "对外"],
            "representative": ["反馈", "需求", "汇总", "传递", "收集"],
            "experience_artist": ["体验", "界面", "交互", "感受", "用户"],
            "critic": ["诤言", "挑刺", "质疑", "审稿", "审查", "批判者", "批判性审阅",
                       "逻辑漏洞", "主旨漂移", "立场错位", "critic", "critique"]
        }
    
    def evaluate_complexity(self, request: str) -> Tuple[TaskComplexity, str]:
        """评估任务复杂度"""
        request_lower = request.lower()
        scores = {}
        
        for complexity, keywords in self.complexity_keywords.items():
            score = 0
            for kw in keywords:
                if kw in request_lower:
                    score += 1
            scores[complexity] = score
        
        # 根据分数学出判断
        # 如果没有匹配关键词，根据长度和句式判断
        if max(scores.values()) == 0:
            if len(request) < 20:
                return TaskComplexity.TRIVIAL, "简短请求，判断为简单任务"
            elif len(request) < 50:
                return TaskComplexity.SIMPLE, "中等长度请求"
            elif len(request) < 100:
                return TaskComplexity.MODERATE, "较复杂请求"
            else:
                return TaskComplexity.COMPLEX, "长请求，判断为复杂任务"
        
        # 返回得分最高的复杂度（从高到低检查，返回第一个匹配最高分的）
        max_score = max(scores.values())
        # 反向遍历：EPIC → COMPLEX → MODERATE → SIMPLE → TRIVIAL
        for c in [TaskComplexity.EPIC, TaskComplexity.COMPLEX, 
                  TaskComplexity.MODERATE, TaskComplexity.SIMPLE, TaskComplexity.TRIVIAL]:
            if scores[c] == max_score:
                # 如果有EPIC关键词但也有SIMPLE词，可能需要升级
                if c == TaskComplexity.TRIVIAL and len(request) > 30:
                    return TaskComplexity.SIMPLE, "请求较长，升级为简单任务"
                return c, f"根据关键词匹配判断: {c.name}"
        
        return TaskComplexity.MODERATE, "默认判断为中等复杂度"
    
    def evaluate_work_type(self, request: str) -> Tuple[WorkType, str]:
        """评估工作类型"""
        request_lower = request.lower()
        scores = {}
        
        for work_type, keywords in self.work_type_keywords.items():
            score = 0
            for kw in keywords:
                if kw in request_lower:
                    score += 1
            scores[work_type] = score
        
        # 优先级判断：MAINTENANCE > CONSTRUCTION > INNOVATION > ACTION
        # 修正：去掉ACTION的优先权，改为末尾判定（避免"检查系统"等请求被误判）
        
        # 紧急词汇 → 最高优先
        urgent_keywords = ["紧急", "立即", "马上", "危机", "critical", "urgent", "asap", "急诊"]
        for kw in urgent_keywords:
            if kw in request_lower:
                return WorkType.ACTION, "检测到紧急关键词，判定为响应型"
        
        # 工作类型判定（阈值>=1，关键词命中即认定）
        # 顺序：MAINTENANCE > CONSTRUCTION > INNOVATION > ACTION
        if scores[WorkType.MAINTENANCE] >= 1:
            return WorkType.MAINTENANCE, "维护特征明显"
        elif scores[WorkType.CONSTRUCTION] >= 1:
            return WorkType.CONSTRUCTION, "建设特征明显"
        elif scores[WorkType.INNOVATION] >= 1:
            return WorkType.INNOVATION, "创新特征明显"
        elif scores[WorkType.ACTION] >= 1:
            return WorkType.ACTION, "响应特征"
        
        # 无任何关键词匹配 → 根据复杂度推断
        # 短请求默认简单任务 → MAINTENANCE（守灯人处理）
        if len(request) < 30:
            return WorkType.MAINTENANCE, "短请求，默认维护型"
        elif len(request) < 80:
            return WorkType.CONSTRUCTION, "中等长度请求，默认建设型"
        else:
            return WorkType.ACTION, "长请求，默认响应型"
    
    def detect_enabling_needs(self, request: str) -> List[Tuple[str, str]]:
        """检测需要的赋能角色"""
        request_lower = request.lower()
        needs = []
        
        for agent_type, keywords in self.enabling_triggers.items():
            for kw in keywords:
                # 英文关键词按完整单词匹配，避免把 critical 识别为 critic。
                if kw.isascii() and not re.search(rf"(?<![a-z]){re.escape(kw)}(?![a-z])", request_lower):
                    continue
                if kw in request_lower:
                    needs.append((agent_type, kw))
                    break
        
        return needs
    
    def select_primary_agent(self, work_type: WorkType, 
                            complexity: TaskComplexity) -> Tuple[str, str]:
        """选择主Agent"""
        agent_map = {
            (WorkType.MAINTENANCE, TaskComplexity.TRIVIAL): ("lighthouse", "守灯人"),
            (WorkType.MAINTENANCE, TaskComplexity.SIMPLE): ("lighthouse", "守灯人"),
            (WorkType.MAINTENANCE, TaskComplexity.MODERATE): ("lighthouse", "守灯人"),
            (WorkType.MAINTENANCE, TaskComplexity.COMPLEX): ("lighthouse", "守灯人"),
            (WorkType.MAINTENANCE, TaskComplexity.EPIC): ("lighthouse", "守灯人"),
            
            (WorkType.INNOVATION, TaskComplexity.TRIVIAL): ("magician", "魔术师"),
            (WorkType.INNOVATION, TaskComplexity.SIMPLE): ("magician", "魔术师"),
            (WorkType.INNOVATION, TaskComplexity.MODERATE): ("magician", "魔术师"),
            (WorkType.INNOVATION, TaskComplexity.COMPLEX): ("magician", "魔术师"),
            (WorkType.INNOVATION, TaskComplexity.EPIC): ("magician", "魔术师"),
            
            (WorkType.CONSTRUCTION, TaskComplexity.TRIVIAL): ("craftsman", "匠人"),
            (WorkType.CONSTRUCTION, TaskComplexity.SIMPLE): ("craftsman", "匠人"),
            (WorkType.CONSTRUCTION, TaskComplexity.MODERATE): ("craftsman", "匠人"),
            (WorkType.CONSTRUCTION, TaskComplexity.COMPLEX): ("craftsman", "匠人"),
            (WorkType.CONSTRUCTION, TaskComplexity.EPIC): ("craftsman", "匠人"),
            
            (WorkType.ACTION, TaskComplexity.TRIVIAL): ("superhero", "超级英雄"),
            (WorkType.ACTION, TaskComplexity.SIMPLE): ("superhero", "超级英雄"),
            (WorkType.ACTION, TaskComplexity.MODERATE): ("superhero", "超级英雄"),
            (WorkType.ACTION, TaskComplexity.COMPLEX): ("craftsman", "匠人"),  # 复杂响应需要匠人
            (WorkType.ACTION, TaskComplexity.EPIC): ("craftsman", "匠人"),  # 超复杂需要匠人
        }
        
        return agent_map.get((work_type, complexity), ("superhero", "超级英雄"))
    
    def route(self, request: str) -> RouteDecision:
        """
        路由决策 - 核心方法
        
        输入：用户请求
        输出：路由决策
        """
        self.logger.info(f"开始路由决策: {request[:50]}...")
        
        # 1. 评估复杂度
        complexity, complexity_reason = self.evaluate_complexity(request)
        
        # 2. 评估工作类型
        work_type, work_type_reason = self.evaluate_work_type(request)
        
        # 3. 选择主Agent
        primary_id, primary_name = self.select_primary_agent(work_type, complexity)
        
        # 4. 检测赋能需求
        enabling_needs = self.detect_enabling_needs(request)
        
        # 5. 根据复杂度决定赋能角色
        supporting_agents = []
        enabling_agents = []
        
        if complexity.value >= TaskComplexity.MODERATE.value:
            # 中等以上复杂度，需要策划人
            if not any(e[0] == "planner" for e in enabling_needs):
                enabling_needs.append(("planner", "复杂度需求"))
        
        if complexity.value >= TaskComplexity.COMPLEX.value:
            # 复杂以上，需要教练
            if not any(e[0] == "coach" for e in enabling_needs):
                enabling_needs.append(("coach", "复杂性支持"))
        
        if complexity.value >= TaskComplexity.EPIC.value:
            # 超复杂，需要组织运营师
            if not any(e[0] == "operator" for e in enabling_needs):
                enabling_needs.append(("operator", "大型协调"))
        
        # 添加检测到的赋能需求
        for agent_type, trigger in enabling_needs:
            if agent_type not in enabling_agents:
                enabling_agents.append(agent_type)
        
        # 6. 决策理由
        reasoning_parts = [
            f"复杂度: {complexity.name} ({complexity_reason})",
            f"工作类型: {work_type.value}型 ({work_type_reason})",
            f"主Agent: {primary_name}",
            f"赋能角色: {', '.join(enabling_agents) if enabling_agents else '无'}"
        ]
        reasoning = "; ".join(reasoning_parts)
        
        # 7. 计算置信度
        confidence = self._calculate_confidence(request, complexity, work_type)
        
        decision = RouteDecision(
            primary_agent=primary_id,
            supporting_agents=supporting_agents,
            enabling_agents=enabling_agents,
            complexity=complexity,
            work_type=work_type,
            reasoning=reasoning,
            confidence=confidence
        )
        
        self.logger.info(f"路由决策完成: {primary_name}, 置信度: {confidence:.2f}")
        return decision
    
    def _calculate_confidence(self, request: str, 
                             complexity: TaskComplexity,
                             work_type: WorkType) -> float:
        """计算决策置信度"""
        base_confidence = 0.7
        
        # 关键词匹配度高，增加置信度
        request_lower = request.lower()
        
        # 工作类型匹配
        matched = sum(1 for kw in self.work_type_keywords[work_type] 
                     if kw in request_lower)
        if matched >= 2:
            base_confidence += 0.15
        elif matched == 1:
            base_confidence += 0.08
        
        # 复杂度匹配
        matched = sum(1 for kw in self.complexity_keywords[complexity]
                     if kw in request_lower)
        if matched >= 1:
            base_confidence += 0.1
        
        return min(base_confidence, 0.98)
    
    def explain_route(self, decision: RouteDecision) -> str:
        """解释路由决策"""
        return f"""
=== 路由决策说明 ===

📊 任务分析:
• 复杂度: {decision.complexity.name} (等级 {decision.complexity.value}/5)
• 工作类型: {decision.work_type.value}型

🎯 Agent选择:
• 主Agent: {decision.primary_agent}
• 置信度: {decision.confidence:.0%}

🔧 赋能角色:
{chr(10).join(f"  • {a}" for a in decision.enabling_agents) if decision.enabling_agents else "  • 无需额外赋能"}

💡 决策理由:
{decision.reasoning}
"""
