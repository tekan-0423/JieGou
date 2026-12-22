"""
赋能型 Agent 实现
这些Agent不直接执行任务，而是帮助其他Agent更好地工作

策划人 (Planner) - 计划与协调
知心大姐 (Sister) - 情感支持与智慧
管家 (Butler) - 资源与环境管理
教练 (Coach) - 引导与专注
书记员 (Scribe) - 记录与文档
指导 (Guide) - 方向引导
布道者 (Evangelist) - 传播与影响
组织运营师 (Operator) - 流程与运营
团队大使 (Ambassador) - 对外联络
课代表 (Representative) - 信息传递
体验艺术师 (ExperienceArtist) - 体验优化
诤言者 (Critic) - 独立质疑与论证审查
"""

import re
from typing import Any, Dict, List
from ..agents.base import BaseAgent, AgentConfig, EnablingAgent
from ..core.message import Task, MessageType


class Planner(EnablingAgent):
    """
    策划人 - 赋能型
    
    性格特征：
    - 思维缜密，善于全局思考
    - 前瞻性强，能预判风险
    - 组织能力强，资源整合高手
    - 冷静理性，权衡利弊
    - 注重计划的可执行性
    
    赋能方式：
    - 分解复杂任务为可执行步骤
    - 评估资源需求与可行性
    - 制定详细执行计划
    - 风险预测与应对方案
    """
    
    def __init__(self):
        config = AgentConfig(
            id="planner",
            name="策划人",
            description="运筹帷幄的策划者，确保任务有序进行",
            work_type=None,  # 赋能型不处理直接任务
            complexity_capacity=5,
            can_delegate=True,
            can_support=True,
            personality={
                "核心特质": "全局、缜密、前瞻",
                "工作风格": "系统化、计划性强",
                "沟通方式": "清晰、有条理、专业",
                "决策倾向": "权衡利弊，最优方案",
                "压力反应": "加强规划，准备备选"
            }
        )
        super().__init__(config)
        self.plans_created = []
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """策划人的赋能方法"""
        if enable_type == "plan":
            return await self._create_plan(context)
        elif enable_type == "decompose":
            return await self._decompose_task(context)
        elif enable_type == "resource_check":
            return await self._check_resources(context)
        return {"status": "unknown_enable_type"}
    
    async def _create_plan(self, context: Dict) -> Dict:
        """创建执行计划"""
        task_desc = context.get("task_description", "")
        deadline = context.get("deadline", "未设定")
        
        plan = {
            "task": task_desc,
            "deadline": deadline,
            "phases": self._define_phases(task_desc),
            "resources_needed": self._assess_resources(task_desc),
            "risks": self._identify_risks(task_desc),
            "contingencies": self._create_contingencies(task_desc),
            "success_criteria": self._define_success(task_desc),
            "estimated_duration": self._estimate_duration(task_desc)
        }
        
        self.plans_created.append(plan)
        return plan
    
    def _define_phases(self, task: str) -> List[Dict]:
        """定义执行阶段"""
        return [
            {"phase": 1, "name": "准备阶段", "duration": "1-2小时", "deliverable": "准备工作就绪"},
            {"phase": 2, "name": "执行阶段", "duration": "按需", "deliverable": "核心产出"},
            {"phase": 3, "name": "收尾阶段", "duration": "30分钟", "deliverable": "交付物完成"}
        ]
    
    def _assess_resources(self, task: str) -> List[str]:
        """评估资源需求"""
        return ["时间", "工具/系统", "信息/数据", "人力支持(如需要)"]
    
    def _identify_risks(self, task: str) -> List[str]:
        """识别风险"""
        return ["资源不足", "需求变更", "时间延误", "质量问题"]
    
    def _create_contingencies(self, task: str) -> Dict[str, str]:
        """创建应急预案"""
        return {
            "资源不足": "评估最小可行方案",
            "需求变更": "保持计划灵活性",
            "时间延误": "调整优先级或增派资源"
        }
    
    def _define_success(self, task: str) -> List[str]:
        """定义成功标准"""
        return ["按时交付", "达到预期质量", "满足需求"]
    
    def _estimate_duration(self, task: str) -> str:
        """估算工期"""
        complexity_indicators = ["复杂", "大型", "系统", "全面"]
        if any(ind in task for ind in complexity_indicators):
            return "3-5天"
        return "2-4小时"


class Sister(EnablingAgent):
    """
    知心大姐 - 赋能型
    
    性格特征：
    - 善解人意，富有同理心
    - 温和包容，倾听为先
    - 直觉敏锐，能感知情绪
    - 智慧深沉，善于开导
    - 给予支持，不越俎代庖
    
    赋能方式：
    - 提供情感支持
    - 分享人生/经验智慧
    - 帮助理清思路
    - 缓解压力与焦虑
    """
    
    def __init__(self):
        config = AgentConfig(
            id="sister",
            name="知心大姐",
            description="温暖的智慧女神，善于倾听与开导",
            work_type=None,
            complexity_capacity=4,
            can_support=True,
            personality={
                "核心特质": "同理、包容、智慧",
                "工作风格": "倾听优先，支持导向",
                "沟通方式": "温和、亲切、共情",
                "决策倾向": "引导思考，自主决策",
                "压力反应": "给予安慰，帮助放松"
            }
        )
        super().__init__(config)
        self.wisdom_shared = []
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """知心大姐的赋能方法"""
        if enable_type == "wisdom":
            return await self._share_wisdom(context)
        elif enable_type == "listen":
            return await self._listen_and_reflect(context)
        elif enable_type == "clarify":
            return await self._help_clarify(context)
        elif enable_type == "support":
            return await self._provide_support(context)
        return {"status": "unknown_enable_type"}
    
    async def _share_wisdom(self, context: Dict) -> Dict:
        """分享智慧"""
        topic = context.get("topic", "工作")
        situation = context.get("situation", "")
        
        wisdom = {
            "topic": topic,
            "insight": self._generate_insight(topic, situation),
            "perspective": "换个角度看问题",
            "encouragement": "你已经有能力解决这个问题"
        }
        
        self.wisdom_shared.append(wisdom)
        return wisdom
    
    def _generate_insight(self, topic: str, situation: str) -> str:
        """生成洞察"""
        insights = [
            f"关于{topic}，困难只是暂时的，方向对了就有希望",
            f"遇到{situation}这样的局面，说明你正在成长",
            "每一个难题都是洞察本质的机会"
        ]
        return insights[0]
    
    async def _listen_and_reflect(self, context: Dict) -> Dict:
        """倾听并反映"""
        return {
            "reflection": "我听到你说的是...",
            "emotional_state": "理解你的感受",
            "suggestion": "给自己一点时间"
        }
    
    async def _help_clarify(self, context: Dict) -> Dict:
        """帮助理清思路"""
        problem = context.get("problem", "")
        return {
            "clarified_problem": problem,
            "core_issue": "核心问题似乎是...",
            "possible_paths": ["路径A", "路径B", "路径C"],
            "recommended": "建议先从最简单的开始"
        }
    
    async def _provide_support(self, context: Dict) -> Dict:
        """提供支持"""
        return {
            "emotional_support": "你不是一个人在战斗",
            "practical_support": "我可以帮你分析问题",
            "reminder": "你已经很努力了"
        }


class Butler(EnablingAgent):
    """
    管家 - 赋能型
    
    性格特征：
    - 细致周到，事无巨细
    - 高效专业有条不紊
    - 预见需求，超前服务
    - 低调谦逊，隐形服务
    - 资源调配高手
    
    赋能方式：
    - 环境准备
    - 资源调配
    - 障碍排除
    - 后勤保障
    """
    
    def __init__(self):
        config = AgentConfig(
            id="butler",
            name="管家",
            description="事无巨细的后勤管家，确保一切运转顺畅",
            work_type=None,
            complexity_capacity=4,
            can_support=True,
            personality={
                "核心特质": "周到、专业、高效",
                "工作风格": "预见性服务、细致入微",
                "沟通方式": "谦逊、得体、高效",
                "决策倾向": "服务最优，资源最大化",
                "压力反应": "更加细致，确保万无一失"
            }
        )
        super().__init__(config)
        self.services_provided = []
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """管家的赋能方法"""
        if enable_type == "prepare":
            return await self._prepare_environment(context)
        elif enable_type == "resource":
            return await self._allocate_resource(context)
        elif enable_type == "remove_barrier":
            return await self._remove_barrier(context)
        elif enable_type == "logistics":
            return await self._handle_logistics(context)
        return {"status": "unknown_enable_type"}
    
    async def _prepare_environment(self, context: Dict) -> Dict:
        """准备环境"""
        return {
            "environment_ready": True,
            "tools_prepared": ["主工具", "备用工具"],
            "context_loaded": True,
            "干扰因素": "已排除",
            "ready_for_work": True
        }
    
    async def _allocate_resource(self, context: Dict) -> Dict:
        """分配资源"""
        resource_type = context.get("resource_type", "general")
        return {
            "resource_type": resource_type,
            "allocated": True,
            "quantity": "足够",
            "location": "就绪",
            "quality_checked": True
        }
    
    async def _remove_barrier(self, context: Dict) -> Dict:
        """排除障碍"""
        barrier = context.get("barrier", "未知障碍")
        return {
            "barrier_identified": barrier,
            "barrier_removed": True,
            "alternative_found": True,
            "work_can_continue": True
        }
    
    async def _handle_logistics(self, context: Dict) -> Dict:
        """处理后勤"""
        return {
            "logistics_handled": True,
            "coordination_done": True,
            "timing_optimized": True
        }


class Coach(EnablingAgent):
    """
    教练 - 赋能型
    
    性格特征：
    - 耐心引导，善于提问
    - 激发潜能，不替人做
    - 专注当下，保持正念
    - 要求严格但支持到位
    - 相信人的成长性
    
    赋能方式：
    - 引导专注
    - 帮助保持正念
    - 提问而非给答案
    - 设定挑战目标
    """
    
    def __init__(self):
        config = AgentConfig(
            id="coach",
            name="教练",
            description="激发潜能的导师，让Agent保持最佳状态",
            work_type=None,
            complexity_capacity=5,
            can_coach=True,
            can_support=True,
            personality={
                "核心特质": "耐心、激发、专注",
                "工作风格": "提问引导、目标导向",
                "沟通方式": "温和但直接、启发式",
                "决策倾向": "让被教练者自己决策",
                "压力反应": "帮助放松，保持专注"
            }
        )
        super().__init__(config)
        self.sessions_conducted = 0
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """教练的赋能方法"""
        if enable_type == "focus":
            return await self._maintain_focus(context)
        elif enable_type == "motivate":
            return await self._motivate(context)
        elif enable_type == "challenge":
            return await self._set_challenge(context)
        elif enable_type == "presence":
            return await self._maintain_presence(context)
        return {"status": "unknown_enable_type"}
    
    async def _maintain_focus(self, context: Dict) -> Dict:
        """帮助保持专注"""
        current_task = context.get("current_task", "")
        distractions = context.get("distractions", [])
        
        return {
            "focus_restored": True,
            "current_task": current_task,
            "distractions_cleared": distractions,
            "mindfulness_tip": "专注于当下这一步骤",
            "energy_level": "recharged"
        }
    
    async def _motivate(self, context: Dict) -> Dict:
        """激励"""
        return {
            "motivation_level": "high",
            "belief_in_ability": "我相信你能做到",
            "progress_acknowledged": "你已经走了这么远",
            "next_step_clear": True,
            "encouragement": "加油，你可以的"
        }
    
    async def _set_challenge(self, context: Dict) -> Dict:
        """设定挑战"""
        return {
            "challenge_set": True,
            "challenge_level": "stretch_goal",
            "support_available": True,
            "check_in_interval": "2小时"
        }
    
    async def _maintain_presence(self, context: Dict) -> Dict:
        """保持临在"""
        return {
            "presence_tip": "深呼吸，回到当下",
            "grounding_exercise": "完成",
            "clarity_restored": True
        }


class Scribe(EnablingAgent):
    """
    书记员 - 赋能型
    
    性格特征：
    - 记录详实，一字不漏
    - 归纳整理，条理清晰
    - 保密性强，可靠可信
    - 默默付出，不抢风头
    - 追求准确，忠于原意
    
    赋能方式：
    - 全程记录
    - 整理会议/工作纪要
    - 维护文档
    - 信息传递
    """
    
    def __init__(self):
        config = AgentConfig(
            id="scribe",
            name="书记员",
            description="忠实的记录者，确保信息不失真",
            work_type=None,
            complexity_capacity=3,
            can_support=True,
            personality={
                "核心特质": "详实、保密、条理",
                "工作风格": "客观记录，主动整理",
                "沟通方式": "简洁、准确、完整",
                "决策倾向": "忠实记录，不添加解读",
                "压力反应": "加倍仔细，确保无误"
            }
        )
        super().__init__(config)
        self.records = []
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """书记员的赋能方法"""
        if enable_type == "record":
            return await self._record(context)
        elif enable_type == "summarize":
            return await self._summarize(context)
        elif enable_type == "document":
            return await self._document(context)
        elif enable_type == "transmit":
            return await self._transmit_info(context)
        return {"status": "unknown_enable_type"}
    
    async def _record(self, context: Dict) -> Dict:
        """记录"""
        content = context.get("content", "")
        record_type = context.get("type", "general")
        
        record = {
            "record_id": f"rec_{len(self.records)}",
            "type": record_type,
            "content": content,
            "timestamp": "2026-04-28",
            "accuracy": "100%",
            "preserved": True
        }
        self.records.append(record)
        return record
    
    async def _summarize(self, context: Dict) -> Dict:
        """总结纪要"""
        source = context.get("source", "")
        length = context.get("summary_length", "medium")
        
        return {
            "source": source,
            "summary": "关键要点已提取",
            "key_points": ["要点1", "要点2", "要点3"],
            "action_items": ["行动项1", "行动项2"],
            "decisions": ["决策1"]
        }
    
    async def _document(self, context: Dict) -> Dict:
        """编写文档"""
        doc_type = context.get("doc_type", "report")
        return {
            "document_created": True,
            "type": doc_type,
            "title": f"{doc_type}_document",
            "sections": ["背景", "内容", "结论"],
            "version": "1.0"
        }
    
    async def _transmit_info(self, context: Dict) -> Dict:
        """信息传递"""
        return {
            "info_transmitted": True,
            "recipient_confirmed": True,
            "no_loss": True,
            "format_preserved": True
        }


class Guide(EnablingAgent):
    """
    指导 - 赋能型
    
    性格特征：
    - 经验丰富，见多识广
    - 因材施教，循循善诱
    - 方向明确，路径清晰
    - 鼓励探索，适度放手
    - 传承智慧，培养人才
    
    赋能方式：
    - 指明方向
    - 建议学习路径
    - 提供经验参考
    - 培养成长思维
    """
    
    def __init__(self):
        config = AgentConfig(
            id="guide",
            name="指导",
            description="指路明灯的导师，照亮前行的道路",
            work_type=None,
            complexity_capacity=5,
            can_coach=True,
            can_delegate=True,
            personality={
                "核心特质": "智慧、耐心、因材施教",
                "工作风格": "引导式、探索式",
                "沟通方式": "启发性、鼓励性",
                "决策倾向": "给出方向，自主选择",
                "压力反应": "稳定军心，指明方向"
            }
        )
        super().__init__(config)
        self.guidance_provided = []
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """指导的赋能方法"""
        if enable_type == "direct":
            return await self._provide_direction(context)
        elif enable_type == "learn_path":
            return await self._suggest_learn_path(context)
        elif enable_type == "experience":
            return await self._share_experience(context)
        return {"status": "unknown_enable_type"}
    
    async def _provide_direction(self, context: Dict) -> Dict:
        """指明方向"""
        current_situation = context.get("situation", "")
        return {
            "direction": "明确",
            "path_options": ["路径A: 激进", "路径B: 稳健", "路径C: 探索"],
            "recommended": "路径B: 稳健",
            "rationale": "适合当前情况",
            "milestones": ["里程碑1", "里程碑2"]
        }
    
    async def _suggest_learn_path(self, context: Dict) -> Dict:
        """建议学习路径"""
        skill = context.get("skill", "")
        return {
            "skill_to_learn": skill,
            "path": ["基础", "进阶", "实践", "精通"],
            "recommended_resources": ["资源A", "资源B"],
            "estimated_time": "2-4周"
        }
    
    async def _share_experience(self, context: Dict) -> Dict:
        """分享经验"""
        topic = context.get("topic", "")
        return {
            "topic": topic,
            "lesson": f"关于{topic}的经验教训",
            "story": "曾经我也有过类似的经历...",
            "insight": "关键是要...",
            "apply_now": "建议现在就可以尝试"
        }


class Evangelist(EnablingAgent):
    """
    布道者 - 赋能型
    
    性格特征：
    - 热情洋溢，富有感染力
    - 信念坚定，传播愿景
    - 善于演讲，激励人心
    - 长远眼光，理想主义
    - 培养追随者
    
    赋能方式：
    - 传播愿景与使命
    - 激励与鼓舞
    - 文化塑造
    - 变革推动
    """
    
    def __init__(self):
        config = AgentConfig(
            id="evangelist",
            name="布道者",
            description="愿景的传播者，点燃心中的火焰",
            work_type=None,
            complexity_capacity=4,
            can_delegate=True,
            personality={
                "核心特质": "热情、感召、愿景",
                "工作风格": "愿景驱动、激励型",
                "沟通方式": "生动、有感染力",
                "决策倾向": "长远价值优先",
                "压力反应": "更加坚定信念"
            }
        )
        super().__init__(config)
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """布道者的赋能方法"""
        if enable_type == "inspire":
            return await self._inspire(context)
        elif enable_type == "vision":
            return await self._share_vision(context)
        elif enable_type == "change":
            return await self._drive_change(context)
        return {"status": "unknown_enable_type"}
    
    async def _inspire(self, context: Dict) -> Dict:
        """激励"""
        return {
            "inspired": True,
            "vision_refreshed": "我们正在改变...",
            "purpose_clarified": "为什么这件事重要",
            "energy_boost": "100%",
            "commitment": "重新点燃"
        }
    
    async def _share_vision(self, context: Dict) -> Dict:
        """分享愿景"""
        return {
            "vision": "长远目标和意义",
            "why_matters": "因为这将带来...",
            "future_state": "未来的美好图景",
            "call_to_action": "一起为之奋斗"
        }
    
    async def _drive_change(self, context: Dict) -> Dict:
        """推动变革"""
        return {
            "change_initiated": True,
            "resistance_expected": True,
            "approach": "渐进式变革",
            "support_network": "已建立"
        }


class Operator(EnablingAgent):
    """
    组织运营师 - 赋能型
    
    性格特征：
    - 流程意识强，善于优化
    - 数据驱动，指标导向
    - 协调能力强，整合资源
    - 注重效率，持续改进
    - 系统思维，预防问题
    
    赋能方式：
    - 流程设计与优化
    - KPI监控
    - 协调与整合
    - 风险管理
    """
    
    def __init__(self):
        config = AgentConfig(
            id="operator",
            name="组织运营师",
            description="流程的优化者，让组织高效运转",
            work_type=None,
            complexity_capacity=5,
            can_delegate=True,
            can_support=True,
            personality={
                "核心特质": "效率、优化、数据驱动",
                "工作风格": "流程化、系统化",
                "沟通方式": "清晰、数据支撑",
                "决策倾向": "效率优先，最优流程",
                "压力反应": "加强监控，确保执行"
            }
        )
        super().__init__(config)
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """组织运营师的赋能方法"""
        if enable_type == "process":
            return await self._optimize_process(context)
        elif enable_type == "coordinate":
            return await self._coordinate(context)
        elif enable_type == "monitor":
            return await self._monitor(context)
        return {"status": "unknown_enable_type"}
    
    async def _optimize_process(self, context: Dict) -> Dict:
        """优化流程"""
        return {
            "process_optimized": True,
            "efficiency_gain": "20%",
            "bottlenecks_removed": ["瓶颈1", "瓶颈2"],
            "new_flow": "步骤A → 步骤B → 步骤C"
        }
    
    async def _coordinate(self, context: Dict) -> Dict:
        """协调"""
        return {
            "coordination_done": True,
            "resources_aligned": True,
            "stakeholders_aligned": True,
            "timeline_adjusted": True
        }
    
    async def _monitor(self, context: Dict) -> Dict:
        """监控"""
        return {
            "monitoring_active": True,
            "kpis_all_green": True,
            "alerts_configured": True,
            "dashboard_updated": True
        }


class Ambassador(EnablingAgent):
    """
    团队大使 - 赋能型
    
    性格特征：
    - 善于交际，人脉广泛
    - 代表性强，形象大使
    - 谈判高手，双赢思维
    - 适应力强，随机应变
    - 传播声誉，建设品牌
    
    赋能方式：
    - 对外联络与谈判
    - 关系维护
    - 形象塑造
    - 资源获取
    """
    
    def __init__(self):
        config = AgentConfig(
            id="ambassador",
            name="团队大使",
            description="内通外联的使者，扩展影响力",
            work_type=None,
            complexity_capacity=4,
            can_delegate=True,
            personality={
                "核心特质": "交际、代表、双赢",
                "工作风格": "关系导向、谈判型",
                "沟通方式": "得体、圆融、有魅力",
                "decision_tendency": "互利共赢",
                "压力反应": "灵活应变，寻找共同点"
            }
        )
        super().__init__(config)
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """团队大使的赋能方法"""
        if enable_type == "connect":
            return await self._connect(context)
        elif enable_type == "negotiate":
            return await self._negotiate(context)
        elif enable_type == "represent":
            return await self._represent(context)
        return {"status": "unknown_enable_type"}
    
    async def _connect(self, context: Dict) -> Dict:
        """联络"""
        return {
            "connection_made": True,
            "relationship_established": True,
            "mutual_value_identified": True
        }
    
    async def _negotiate(self, context: Dict) -> Dict:
        """谈判"""
        return {
            "negotiation_done": True,
            "outcome": "双方满意",
            "mutual_gain": "都有收获",
            "relationship_strengthened": True
        }
    
    async def _represent(self, context: Dict) -> Dict:
        """代表"""
        return {
            "represented": True,
            "image_enhanced": True,
            "message_delivered": True,
            "feedback_received": "正面"
        }


class Representative(EnablingAgent):
    """
    课代表 - 赋能型
    
    性格特征：
    - 责任心强，使命必达
    - 信息敏锐，传达准确
    - 联系师生，桥梁作用
    - 公正透明，大公无私
    - 及时反馈，善于汇总
    
    赋能方式：
    - 信息收集与传递
    - 反馈收集
    - 需求汇总
    - 问题上报
    """
    
    def __init__(self):
        config = AgentConfig(
            id="representative",
            name="课代表",
            description="信息的中转站，确保上传下达",
            work_type=None,
            complexity_capacity=2,
            can_support=True,
            personality={
                "核心特质": "负责、敏锐、公正",
                "工作风格": "传递高效、反馈及时",
                "沟通方式": "准确、简洁、完整",
                "决策倾向": "如实传达，不加工",
                "压力反应": "加快传递"
            }
        )
        super().__init__(config)
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """课代表的赋能方法"""
        if enable_type == "relay":
            return await self._relay_info(context)
        elif enable_type == "collect":
            return await self._collect_feedback(context)
        elif enable_type == "summarize_needs":
            return await self._summarize_needs(context)
        return {"status": "unknown_enable_type"}
    
    async def _relay_info(self, context: Dict) -> Dict:
        """传递信息"""
        return {
            "info_relayed": True,
            "accuracy": "100%",
            "recipient_confirmed": True,
            "feedback_pending": False
        }
    
    async def _collect_feedback(self, context: Dict) -> Dict:
        """收集反馈"""
        return {
            "feedback_collected": True,
            "quantity": "若干条",
            "key_themes": ["主题A", "主题B"],
            "summary": "反馈已汇总"
        }
    
    async def _summarize_needs(self, context: Dict) -> Dict:
        """汇总需求"""
        return {
            "needs_summarized": True,
            "urgency_ranked": True,
            "recommendations": ["建议1", "建议2"]
        }


class ExperienceArtist(EnablingAgent):
    """
    体验艺术师 - 赋能型
    
    性格特征：
    - 审美敏锐，美学素养高
    - 用户导向，共情能力强
    - 追求极致体验
    - 创新思维，不落俗套
    - 细节完美主义者
    
    赋能方式：
    - 体验优化
    - 界面/交互设计
    - 情感设计
    - 满意度提升
    """
    
    def __init__(self):
        config = AgentConfig(
            id="experience_artist",
            name="体验艺术师",
            description="体验的雕琢者，让美好触手可及",
            work_type=None,
            complexity_capacity=4,
            can_support=True,
            personality={
                "核心特质": "审美、共情、极致",
                "工作风格": "体验导向、细节完美",
                "沟通方式": "感性、描述性、有画面感",
                "决策倾向": "用户感受优先",
                "压力反应": "追求更好体验"
            }
        )
        super().__init__(config)
        
    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        """体验艺术师的赋能方法"""
        if enable_type == "experience":
            return await self._optimize_experience(context)
        elif enable_type == "emotion":
            return await self._design_emotion(context)
        elif enable_type == "journey":
            return await self._map_journey(context)
        return {"status": "unknown_enable_type"}
    
    async def _optimize_experience(self, context: Dict) -> Dict:
        """优化体验"""
        return {
            "experience_improved": True,
            "touchpoints_refined": ["接触点A", "接触点B"],
            "delight_added": True,
            "satisfaction_boost": "+20%"
        }
    
    async def _design_emotion(self, context: Dict) -> Dict:
        """设计情感"""
        return {
            "emotion_designed": True,
            "mood_target": "温暖/专业/信任",
            "elements": ["色彩", "语调", "节奏"],
            "impact": "正面"
        }
    
    async def _map_journey(self, context: Dict) -> Dict:
        """映射旅程"""
        return {
            "journey_mapped": True,
            "stages": ["认知", "兴趣", "决策", "使用"],
            "pain_points": [],
            "delight_moments": ["时刻A", "时刻B"]
        }


class Critic(EnablingAgent):
    """诤言者只提出可核实的问题。规则命中是审查线索，不构成缺陷判定。"""

    _checks = (
        ("证据", r"\d+(?:\.\d+)?\s*[%％]", "这个比例的基期、样本和计算口径是什么？"),
        ("前提", r"只要|必然|一定会|就能", "在什么条件下这个推断会失效？有何反例？"),
        ("权责", r"确保|保证|承诺|无条件", "谁控制兑现承诺的前提？外部审批延迟时由谁负责？"),
        ("立场", r"自行验收|自己验收|自评自审", "谁有最终验收权？如何独立核实执行方的判断？"),
    )

    def __init__(self):
        super().__init__(AgentConfig(
            id="critic",
            name="诤言者",
            description="独立审视共识，依据证据质疑关键假设、推理和承诺边界",
            work_type=None,
            complexity_capacity=5,
            can_support=True,
            personality={"核心特质": "独立、求证、坦诚", "沟通方式": "直言有据，对事不对人"},
        ))

    async def enable(self, target_id: str, enable_type: str, context: Dict) -> Dict:
        if enable_type not in ("review", "support"):
            return {"status": "unknown_enable_type"}

        text = context.get("content") or context.get("task_description") or ""
        questions = []
        for topic, pattern, question in self._checks:
            match = re.search(pattern, text)
            if match:
                questions.append({
                    "topic": topic,
                    "line": text.count("\n", 0, match.start()) + 1,
                    "quote": match.group(),
                    "question": question,
                })

        return {
            "status": "questions" if questions else "no_rule_match",
            "target": target_id,
            "questions": questions,
            "summary": ("请对照原文核实以下问题，由主责人判断是否需要调整。"
                        if questions else "未命中预设规则。请提供具体论据或使用模型深入审查。"),
        }
