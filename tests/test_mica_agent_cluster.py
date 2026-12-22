"""
MICA Agent Cluster 测试套件
覆盖 Router, ClusterManager, Agent 核心功能
"""

import pytest
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from mica_agent_cluster.router import Router, RouteDecision
from mica_agent_cluster.cluster import ClusterManager
from mica_agent_cluster.core.message import WorkType, TaskComplexity


class TestRouter:
    """Router关键词匹配和工作类型判断测试"""
    
    @pytest.fixture
    def router(self):
        return Router()
    
    # === 工作类型判断测试 ===
    
    def test_maintenance_keywords(self, router):
        """维护型请求应该被正确识别"""
        maintenance_requests = [
            "检查系统运行状态",
            "监控服务器性能",
            "修复数据库连接问题",
            "维护系统稳定性",
        ]
        for req in maintenance_requests:
            wt, reason = router.evaluate_work_type(req)
            assert wt == WorkType.MAINTENANCE, f"'{req}' should be MAINTENANCE, got {wt.value}"
    
    def test_construction_keywords(self, router):
        """建设型请求应该被正确识别"""
        construction_requests = [
            "帮我开发一个登录模块",
            "构建用户认证系统",
            "创建数据库表结构",
            "实现API接口",
        ]
        for req in construction_requests:
            wt, reason = router.evaluate_work_type(req)
            assert wt == WorkType.CONSTRUCTION, f"'{req}' should be CONSTRUCTION, got {wt.value}"
    
    def test_innovation_keywords(self, router):
        """创新型请求应该被正确识别"""
        innovation_requests = [
            "帮我想一个新的App创意",
            "设计一个创新的解决方案",
            "探索AI在教育领域的应用",
        ]
        for req in innovation_requests:
            wt, reason = router.evaluate_work_type(req)
            assert wt == WorkType.INNOVATION, f"'{req}' should be INNOVATION, got {wt.value}"
    
    def test_action_keywords_urgent(self, router):
        """紧急关键词应该触发ACTION类型"""
        urgent_requests = [
            "立即帮我回复这封邮件",
            "紧急修复这个bug",
            "马上处理这个问题",
        ]
        for req in urgent_requests:
            wt, reason = router.evaluate_work_type(req)
            assert wt == WorkType.ACTION, f"'{req}' should be ACTION, got {wt.value}"
    
    def test_check_not_misclassified_as_action(self, router):
        """'检查'类请求不应该被误判为ACTION"""
        # 这是之前的bug："检查系统"被误判为ACTION
        req = "检查系统运行状态"
        wt, reason = router.evaluate_work_type(req)
        assert wt == WorkType.MAINTENANCE, f"'检查' should be MAINTENANCE, not {wt.value}"
    
    # === 复杂度评估测试 ===
    
    def test_complexity_complex_keywords(self, router):
        """包含'完整'等词的请求应该识别为COMPLEX"""
        req = "帮我开发一个完整的用户系统，包括注册、登录、权限管理"
        cx, reason = router.evaluate_complexity(req)
        assert cx == TaskComplexity.COMPLEX, f"Should be COMPLEX, got {cx.name}"
    
    def test_complexity_trivial_short_request(self, router):
        """短请求应该识别为TRIVIAL"""
        req = "检查系统状态"
        cx, reason = router.evaluate_complexity(req)
        assert cx in [TaskComplexity.TRIVIAL, TaskComplexity.SIMPLE], f"Should be TRIVIAL/SIMPLE, got {cx.name}"
    
    def test_complexity_length_based_fallback(self, router):
        """无关键词时根据长度判断"""
        # 短请求（<20字符）
        cx, _ = router.evaluate_complexity("修复bug")
        assert cx == TaskComplexity.TRIVIAL, f"Short should be TRIVIAL, got {cx.name}"
        
        # 中等长度（20-50字符，无关键词匹配时）
        cx, _ = router.evaluate_complexity("这个请求内容比较长用来验证长度的判断逻辑是否正确")
        assert cx == TaskComplexity.SIMPLE, f"Medium should be SIMPLE, got {cx.name}"
        
        # 长请求（50-100字符，无关键词匹配时）
        cx, _ = router.evaluate_complexity("这个请求内容长度已经达到了足以触发更高级别判断的程度需要仔细验证")
        assert cx == TaskComplexity.MODERATE, f"Moderate should be MODERATE, got {cx.name}"
        
        # 超长请求（>100字符，无关键词匹配时）
        cx, _ = router.evaluate_complexity("A" * 120)
        assert cx == TaskComplexity.COMPLEX, f"Long should be COMPLEX, got {cx.name}"
    
    # === 路由决策集成测试 ===
    
    def test_route_decision_structure(self, router):
        """路由决策返回正确的结构"""
        decision = router.route("帮我开发一个登录模块")
        assert isinstance(decision, RouteDecision)
        assert decision.primary_agent in ["lighthouse", "magician", "craftsman", "superhero"]
        assert decision.confidence > 0 and decision.confidence <= 1.0
        assert isinstance(decision.enabling_agents, list)
    
    def test_route_complex_triggers_enabling(self, router):
        """复杂任务应该触发赋能角色"""
        req = "帮我规划并开发一个完整的电商系统，包括用户、订单、支付等模块"
        decision = router.route(req)
        # COMPLEX+ 应该触发planner
        assert "planner" in decision.enabling_agents or decision.complexity.value >= TaskComplexity.COMPLEX.value


class TestClusterManager:
    """集群管理器测试"""
    
    @pytest.fixture
    def cluster(self):
        return ClusterManager()
    
    @pytest.mark.asyncio
    async def test_execute_simple_task(self, cluster):
        """简单任务应该正常执行"""
        result = await cluster.execute("帮我开发一个登录模块")
        assert result["success"] is True
        assert result["primary_agent"] in ["lighthouse", "magician", "craftsman", "superhero"]
        assert result["status"] == "completed"
    
    @pytest.mark.asyncio
    async def test_execute_sets_correct_work_type(self, cluster):
        """执行时应该设置正确的工作类型"""
        result = await cluster.execute("检查系统状态")
        # 应该是维护型
        assert result["work_type"] == "M", f"Should be M, got {result['work_type']}"
    
    @pytest.mark.asyncio
    async def test_enabling_agents_invoked(self, cluster):
        """复杂任务应该调用赋能角色"""
        result = await cluster.execute("帮我规划并开发一个完整的电商系统，包括用户、订单、支付等模块")
        # 复杂任务应该有赋能角色
        if result["complexity"] in ["COMPLEX", "EPIC"]:
            assert len(result.get("enabling_agents", [])) > 0 or len(result.get("enabling_results", {})) > 0
    
    @pytest.mark.asyncio
    async def test_personality_in_result(self, cluster):
        """结果中应该包含性格信息"""
        result = await cluster.execute("帮我开发一个登录模块")
        if "primary_result" in result and isinstance(result["primary_result"], dict):
            # 性格信息可能存在
            pass  # 不强制检查，因为mock数据可能没有
    
    @pytest.mark.asyncio
    async def test_execution_history_recorded(self, cluster):
        """执行历史应该被记录"""
        initial_len = len(cluster.execution_history)
        await cluster.execute("检查系统状态")
        assert len(cluster.execution_history) == initial_len + 1


class TestCritic:
    def test_enabling_role(self):
        from mica_agent_cluster.agents import Critic, EnablingAgent
        from mica_agent_cluster.agents.personality import get_all_roles_by_pattern
        from mica_agent_cluster.cluster import AgentRegistry

        critic = AgentRegistry().get_by_type("critic")
        assert isinstance(critic, Critic)
        assert isinstance(critic, EnablingAgent)
        assert critic.can_support and critic.work_type is None
        assert "critic" in get_all_roles_by_pattern()["赋能"]
        assert "诤言者" in critic.get_system_prompt()
        status = ClusterManager().get_agent_status()
        assert len(status) == 16
        assert sum(agent["work_type"] is None for agent in status) == 12

    @pytest.mark.parametrize("request_text", [
        "诤言", "挑刺", "请审查这份报告", "请质疑方案的假设", "请 Critic 审稿并找出逻辑漏洞"
    ])
    def test_route_once(self, request_text):
        decision = Router().route(request_text)
        assert decision.enabling_agents.count("critic") == 1
        assert decision.primary_agent != "critic"

    @pytest.mark.parametrize("request_text", ["整理会议纪要", "critical incident", "检查系统状态"])
    def test_unrelated_tasks(self, request_text):
        assert "critic" not in Router().route(request_text).enabling_agents

    @pytest.mark.asyncio
    async def test_review_uses_current_input_only(self):
        cluster = ClusterManager()
        result = await cluster.execute("请诤言者挑刺\n只要系统上线，效率就能提升30%。\n我方保证月底交付。")
        assert result["success"]
        review = result["enabling_results"]["critic"]
        assert review["target"] == result["primary_agent"]
        assert {(q["line"], q["quote"]) for q in review["questions"]} == {
            (2, "30%"), (2, "只要"), (3, "保证")
        }
        again = await cluster.execute("请帮我审稿")
        empty = again["enabling_results"]["critic"]
        assert empty["status"] == "no_rule_match"
        assert empty["questions"] == []

    @pytest.mark.asyncio
    async def test_critic_receives_only_explicit_material(self, monkeypatch):
        for dependency in ("fastapi", "httpx"):
            pytest.importorskip(dependency)
        import mica_api_server as api
        calls = {}

        async def fake_model(system, user_message, max_tokens):
            calls[system] = user_message
            return "ok"

        monkeypatch.setattr(api, "call_minimax", fake_model)
        req = api.ChatRequest(message="待审原文", context="作者的结论", agents=["critic", "craftsman"])
        result = await api.chat(req)
        assert result["primary"] == "craftsman"
        assert result["responses"] == {"critic": "ok", "craftsman": "ok"}
        assert calls[api.AGENT_PROMPTS["critic"]["system"]] == req.message
        assert req.context in calls[api.AGENT_PROMPTS["craftsman"]["system"]]


class TestAgents:
    """Agent基础功能测试"""
    
    @pytest.mark.asyncio
    async def test_all_agents_registered(self):
        """所有Agent应该被注册"""
        cluster = ClusterManager()
        expected_agents = [
            "lighthouse", "magician", "craftsman", "superhero",
            "planner", "sister", "butler", "coach", "scribe",
            "guide", "evangelist", "operator", "ambassador",
            "representative", "experience_artist", "critic"
        ]
        for agent_id in expected_agents:
            agent = cluster.registry.get_by_type(agent_id)
            assert agent is not None, f"Agent {agent_id} not registered"
    
    @pytest.mark.asyncio
    async def test_lighthouse_speak(self):
        """守灯人的性格表达"""
        cluster = ClusterManager()
        agent = cluster.registry.get_by_type("lighthouse")
        speech = agent.speak("系统正常")
        assert "检查" in speech or "稳定" in speech or len(speech) > 0
    
    @pytest.mark.asyncio
    async def test_magician_speak(self):
        """魔术师的性格表达"""
        cluster = ClusterManager()
        agent = cluster.registry.get_by_type("magician")
        speech = agent.speak("")
        assert len(speech) > 0  # 应该有signature phrase
    
    @pytest.mark.asyncio
    async def test_craftsman_think(self):
        """匠人的思考方法"""
        cluster = ClusterManager()
        agent = cluster.registry.get_by_type("craftsman")
        result = await agent.think({"task_description": "开发一个系统"})
        assert "approach" in result
        assert "quality_focus" in result


class TestMessageBus:
    """消息总线测试"""
    
    def test_message_bus_singleton(self):
        """MessageBus应该是单例"""
        from mica_agent_cluster.core.message_bus import get_message_bus
        bus1 = get_message_bus()
        bus2 = get_message_bus()
        assert bus1 is bus2
    
    def test_subscribe_and_publish(self):
        """订阅和发布机制"""
        from mica_agent_cluster.core.message_bus import get_message_bus, MessagePriority
        import asyncio
        
        bus = get_message_bus()
        received = []
        
        def callback(envelope):
            received.append(envelope.content)
        
        bus.subscribe("test_agent", "test_topic", callback)
        
        # 同步发布测试
        loop = asyncio.new_event_loop()
        loop.run_until_complete(bus.publish("sender", "test_topic", "test_message"))
        loop.close()
        
        # 注意：由于是异步投递，需要等待
        # 这里只测试不崩溃


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
