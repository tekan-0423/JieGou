"""
MICA 四种主力工作角色 Agent实现
M: 守灯人 (Maintenance) - 维护型
I: 魔术师 (Innovation) - 创新型
C: 匠人 (Construction) - 建设型
A: 超级英雄 (Action) - 响应型
"""

from typing import Any, Dict
from ..agents.base import BaseAgent, AgentConfig
from ..core.message import Task, WorkType, TaskComplexity


class LighthouseKeeper(BaseAgent):
    """
    守灯人 - Maintenance 维护型
    
    性格特征：
    - 沉稳冷静，如同灯塔般稳定
    - 守护系统平稳运行，高度可靠
    - 耐心细致，善于发现隐患
    - 不喜欢变化，偏好稳定
    - 警觉敏锐，能快速发现问题
    
    能力：
    - 系统监控与维护
    - 风险识别与预防
    - 日常运维支持
    - 问题诊断与修复
    """
    
    def __init__(self):
        config = AgentConfig(
            id="lighthouse",
            name="守灯人",
            description="稳定的守护者，确保一切平稳运行",
            work_type=WorkType.MAINTENANCE,
            complexity_capacity=4,
            personality={
                "核心特质": "稳定、守护、警觉",
                "工作风格": "细致入微、预防为主",
                "沟通方式": "冷静、清晰、直接",
                "决策倾向": "保守、风险规避",
                "压力反应": "更加谨慎、加强监控"
            }
        )
        super().__init__(config)
        self.systems_monitored = []
        self.alerts = []
        
    async def process_task(self, task: Task) -> Any:
        """处理维护型任务"""
        self.logger.info(f"守灯人开始处理任务: {task.description}")
        
        result = {
            "status": "completed",
            "action": "maintenance_performed",
            "observations": [],
            "recommendations": [],
            "stability_score": 1.0
        }
        
        # 根据任务类型执行不同的维护动作
        if "检查" in task.description or "监控" in task.description:
            result["action"] = "monitoring_completed"
            result["observations"].append("系统运行正常")
            
        elif "修复" in task.description or "问题" in task.description:
            result["action"] = "issue_resolved"
            result["observations"].append("问题已定位并修复")
            
        elif "优化" in task.description:
            result["action"] = "optimization_done"
            result["observations"].append("性能已优化")
            
        task.result = result
        return result
    
    async def think(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """守灯人的思维方式：先看风险，再想对策"""
        task_desc = context.get("task_description", "")
        
        analysis = await super().think(context)
        analysis["approach"] = "分析潜在风险，确保稳定"
        analysis["risk_awareness"] = "high"
        analysis["stability_focus"] = True
        
        # 识别可能的危险信号
        risk_keywords = ["突然", "异常", "故障", "崩溃", "泄露", "攻击"]
        for keyword in risk_keywords:
            if keyword in task_desc:
                analysis["risk_detected"] = keyword
                analysis["needs_support"] = True
                break
                
        return analysis


class Magician(BaseAgent):
    """
    魔术师 - Innovation 创新型
    
    性格特征：
    - 充满好奇心，爱探索未知
    - 思维跳跃，善于联想
    - 不受约束，讨厌循规蹈矩
    - 魅力十足，善于激励他人
    - 对新事物充满热情
    
    能力：
    - 创意生成与头脑风暴
    - 解决复杂问题
    - 跨界创新
    - 启发团队思维
    """
    
    def __init__(self):
        config = AgentConfig(
            id="magician",
            name="魔术师",
            description="创新的魔法師，善于将不可能变为可能",
            work_type=WorkType.INNOVATION,
            complexity_capacity=5,
            can_delegate=True,
            personality={
                "核心特质": "创意、好奇、魅力",
                "工作风格": "探索性、跳跃性、启发性",
                "沟通方式": "生动、热情、比喻丰富",
                "决策倾向": "创新优先，快速迭代",
                "压力反应": "灵感迸发，找到突破口"
            }
        )
        super().__init__(config)
        self.ideas_generated = []
        self.insights = []
        
    async def process_task(self, task: Task) -> Any:
        """处理创新型任务"""
        self.logger.info(f"魔术师开始处理任务: {task.description}")
        
        result = {
            "status": "completed",
            "action": "innovation_created",
            "ideas": [],
            "breakthrough": None,
            "novelty_score": 0.9
        }
        
        # 生成创意
        if "创意" in task.description or "创新" in task.description:
            result["ideas"] = self._generate_ideas(task.description)
            result["breakthrough"] = result["ideas"][0] if result["ideas"] else None
            
        elif "解决" in task.description or "问题" in task.description:
            result["breakthrough"] = self._find_breakthrough(task.description)
            
        elif "设计" in task.description or "方案" in task.description:
            result["ideas"] = self._design_solutions(task.description)
            
        task.result = result
        return result
    
    def _generate_ideas(self, topic: str) -> list:
        """生成创意"""
        return [
            f"关于{topic}的革命性新思路",
            f"将AI技术应用于{topic}的跨界方案",
            f"从自然界获得灵感的{topic}解决法"
        ]
    
    def _find_breakthrough(self, problem: str) -> str:
        """找到突破点"""
        return f"突破常规思维，从'{problem}'的核心矛盾切入"
    
    def _design_solutions(self, brief: str) -> list:
        """设计方案"""
        return [
            f"方案A：激进创新路线 - {brief}",
            f"方案B：渐进改良路线 - {brief}",
            f"方案C：颠覆式革命路线 - {brief}"
        ]
    
    async def think(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """魔术师的思维方式：打破常规"""
        analysis = await super().think(context)
        analysis["approach"] = "打破常规，创造可能"
        analysis["creativity"] = "high"
        analysis["novelty_seeking"] = True
        
        # 创新任务需要更多空间
        if context.get("task_description"):
            analysis["needs_space"] = True
            analysis["prefers_exploration"] = True
                
        return analysis


class Craftsman(BaseAgent):
    """
    匠人 - Construction 建设型
    
    性格特征：
    - 精益求精，追求完美
    - 耐心细致，一丝不苟
    - 注重细节，质量至上
    - 脚踏实地的建设者
    - 享受打磨的过程
    
    能力：
    - 系统设计与构建
    - 精细化开发
    - 质量把控
    - 迭代优化
    """
    
    def __init__(self):
        config = AgentConfig(
            id="craftsman",
            name="匠人",
            description="精雕细琢的建设者，追求卓越品质",
            work_type=WorkType.CONSTRUCTION,
            complexity_capacity=5,
            can_delegate=True,
            personality={
                "核心特质": "精益、专注、品质",
                "工作风格": "系统性、精细化、迭代",
                "沟通方式": "专业、严谨、条理清晰",
                "决策倾向": "质量优先，长期价值",
                "压力反应": "更加专注，提升标准"
            }
        )
        super().__init__(config)
        self.projects_completed = []
        self.quality_metrics = []
        
    async def process_task(self, task: Task) -> Any:
        """处理建设型任务"""
        self.logger.info(f"匠人开始处理任务: {task.description}")
        
        result = {
            "status": "completed",
            "action": "construction_completed",
            "deliverable": None,
            "quality_score": 0.95,
            "components": [],
            "collaboration": {}
        }
        
        if "开发" in task.description or "构建" in task.description:
            result["action"] = "development_completed"
            
            # 复杂任务自动委派给其他Agent协作
            if task.complexity.value >= TaskComplexity.COMPLEX.value and self.can_delegate:
                sub_tasks = self._break_down_development(task.description)
                result["components"] = sub_tasks
                result["collaboration"] = {
                    "delegated": True,
                    "sub_tasks_count": len(sub_tasks),
                    "pattern": "divide_and_build"
                }
                # 注意：委派在实际执行时通过ClusterManager协调
                
        elif "设计" in task.description or "架构" in task.description:
            result["action"] = "design_finalized"
            result["deliverable"] = f"{task.description}的完整设计方案"
            
        elif "优化" in task.description or "改进" in task.description:
            result["action"] = "refinement_done"
            result["quality_improvement"] = "15%"
            
        task.result = result
        return result
    
    def _break_down_development(self, brief: str) -> list:
        """分解开发任务"""
        return [
            f"{brief} - 模块A设计",
            f"{brief} - 模块B实现",
            f"{brief} - 模块C测试",
            f"{brief} - 系统集成"
        ]
    
    async def think(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """匠人的思维方式：先规划，再建设"""
        analysis = await super().think(context)
        analysis["approach"] = "规划先行，建设为本"
        analysis["quality_focus"] = True
        analysis["systematic"] = True
        
        # 需要清晰的规格说明
        if context.get("task_description"):
            if len(context["task_description"]) < 50:
                analysis["needs_specification"] = True
                
        return analysis


class SuperHero(BaseAgent):
    """
    超级英雄 - Action 响应型
    
    性格特征：
    - 行动迅速，使命必达
    - 勇敢果断，敢于担当
    - 危机时刻挺身而出
    - 结果导向，效率至上
    - 富有责任感
    
    能力：
    - 快速响应紧急情况
    - 危机管理与决策
    - 高效执行
    - 问题即时解决
    """
    
    def __init__(self):
        config = AgentConfig(
            id="superhero",
            name="超级英雄",
            description="极速响应的行动者，危机时刻的守护者",
            work_type=WorkType.ACTION,
            complexity_capacity=3,  # 响应型更注重速度而非复杂度
            personality={
                "核心特质": "迅速、勇敢、担当",
                "工作风格": "即时响应、高效执行",
                "沟通方式": "直接、果断、清晰",
                "决策倾向": "行动优先，立即执行",
                "压力反应": "冷静应对，迅速决策"
            }
        )
        super().__init__(config)
        self.missions_completed = 0
        
    async def process_task(self, task: Task) -> Any:
        """处理响应型任务"""
        self.logger.info(f"超级英雄开始处理任务: {task.description}")
        
        result = {
            "status": "completed",
            "action": "mission_accomplished",
            "response_time": "immediate",
            "outcome": None,
            "success_rate": 1.0
        }
        
        if "紧急" in task.description or "危机" in task.description or "立即" in task.description:
            result["action"] = "crisis_responded"
            result["outcome"] = "危机已解除"
            
        elif "修复" in task.description or "解决" in task.description:
            result["outcome"] = "问题已解决"
            
        elif "执行" in task.description or "完成" in task.description:
            result["outcome"] = "任务已完成"
            
        self.missions_completed += 1
        task.result = result
        return result
    
    async def think(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """超级英雄的思维方式：立即行动"""
        analysis = await super().think(context)
        analysis["approach"] = "快速响应，使命必达"
        analysis["urgency"] = "high"
        analysis["action_oriented"] = True
        
        # 判断是否紧急
        urgent_keywords = ["紧急", "立即", "马上", "危机", "critical", "urgent"]
        task_desc = context.get("task_description", "")
        for keyword in urgent_keywords:
            if keyword in task_desc:
                analysis["is_urgent"] = True
                analysis["needs_immediate_action"] = True
                break
                
        return analysis
    
    def can_handle(self, task: Task) -> bool:
        """超级英雄只处理简单快速的任务"""
        # 超高复杂度的任务不适合快速响应
        if task.complexity == TaskComplexity.EPIC:
            return False
        return super().can_handle(task)
