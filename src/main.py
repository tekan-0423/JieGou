"""
MICA Agent Cluster - 命令行演示
"""

import asyncio
import sys
from cluster import ClusterManager


async def demo():
    """演示MICA Agent Cluster"""
    print("=" * 60)
    print("MICA Agent Cluster Framework - 演示")
    print("=" * 60)
    
    cluster = ClusterManager()
    
    # 测试用例
    test_cases = [
        # 简单响应型任务
        ("立即帮我回复这封邮件", "A - 简单响应"),
        
        # 维护型任务
        ("检查一下系统运行状态", "M - 维护型"),
        
        # 创新型任务
        ("帮我想一个新的App创意", "I - 创新型"),
        
        # 建设型任务
        ("开发一个用户登录模块", "C - 建设型"),
        
        # 复杂任务（需要赋能）
        ("帮我规划并开发一个完整的电商系统，包括用户、订单、支付等模块", "C+ - 复杂建设"),
        
        # 带情感支持需求的任务
        ("我最近工作压力很大，不知道该怎么办，感觉很迷茫", "需要知心大姐"),
    ]
    
    print("\n📋 测试用例执行\n")
    
    for i, (request, description) in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"测试 {i}: {description}")
        print(f"请求: {request}")
        print("-" * 60)
        
        # 先展示路由决策
        decision_str = await cluster.explain(request)
        print(decision_str)
        
        # 执行
        result = await cluster.execute(request)
        
        print(f"\n✅ 执行结果:")
        print(f"  状态: {result['status']}")
        print(f"  主Agent: {result['primary_agent']}")
        print(f"  赋能角色: {result.get('enabling_agents', []) or '无'}")
        print(f"  主Agent结果: {result['primary_result']}")
        
        if result.get('enabling_results'):
            print(f"  赋能结果:")
            for agent_id, en_result in result['enabling_results'].items():
                print(f"    {agent_id}: {str(en_result)[:80]}...")
    
    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)


async def interactive_mode():
    """交互模式"""
    print("=" * 60)
    print("MICA Agent Cluster - 交互模式")
    print("输入你的请求，系统自动选择合适的Agent处理")
    print("输入 'quit' 或 'exit' 退出")
    print("输入 'status' 查看Agent状态")
    print("输入 'history' 查看执行历史")
    print("=" * 60)
    
    cluster = ClusterManager()
    
    while True:
        try:
            request = input("\n🎯 请输入请求: ").strip()
            
            if request.lower() in ['quit', 'exit', '退出']:
                print("再见！")
                break
            
            if request.lower() == 'status':
                agents = cluster.get_agent_status()
                print("\n📊 Agent状态:")
                for agent in agents:
                    print(f"  {agent['name']} ({agent['id']}) - "
                          f"类型:{agent['work_type']} 能力:{agent['complexity_capacity']}")
                continue
            
            if request.lower() == 'history':
                history = cluster.get_history()
                print(f"\n📜 执行历史 ({len(history)}条):")
                for h in history[-5:]:
                    print(f"  [{h['status']}] {h['primary_agent']}: {h['task_description'][:40]}...")
                continue
            
            if not request:
                continue
            
            # 解释决策
            print("\n📋 路由决策:")
            print(await cluster.explain(request))
            
            # 执行
            result = await cluster.execute(request)
            
            print(f"\n✅ 执行结果:")
            print(f"  成功: {result['success']}")
            print(f"  主Agent: {result['primary_agent']}")
            print(f"  赋能角色: {result.get('enabling_agents', []) or '无'}")
            print(f"  状态: {result['status']}")
            
        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n❌ 错误: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        asyncio.run(interactive_mode())
    else:
        asyncio.run(demo())
