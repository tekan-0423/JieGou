"""
MICA Agent Cluster CLI - 命令行交互入口
支持交互模式和批处理模式
"""

import asyncio
import sys
import argparse
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mica_agent_cluster import ClusterManager


def print_critic_review(result):
    review = result.get("enabling_results", {}).get("critic")
    if review:
        print(f"诤言者：{review['summary']}")
        for item in review["questions"]:
            print(f"  第{item['line']}行「{item['quote']}」 {item['question']}")


async def interactive_mode(cluster: ClusterManager):
    """交互模式"""
    print("=" * 60)
    print("MICA Agent Cluster - 交互模式")
    print("输入你的请求，系统自动选择合适的Agent处理")
    print("输入 'quit' 或 'exit' 退出")
    print("输入 'status' 查看Agent状态")
    print("输入 'history' 查看执行历史")
    print("输入 'explain <请求>' 只查看路由决策")
    print("=" * 60)
    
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
                    wt = agent.get('work_type') or '赋能型'
                    cap = agent.get('complexity_capacity', '-')
                    print(f"  {agent['name']} ({agent['id']}) - 类型:{wt} 能力:{cap}")
                continue
            
            if request.lower() == 'history':
                history = cluster.get_history()
                print(f"\n📜 执行历史 ({len(history)}条):")
                if not history:
                    print("  (空)")
                for h in history[-10:]:
                    status_icon = "✅" if h['status'] == 'completed' else "❌"
                    desc = h.get('task_description', h.get('task_id', ''))[:40]
                    print(f"  {status_icon} [{h['primary_agent']}] {desc}")
                continue
            
            if request.lower().startswith('explain '):
                req = request[8:].strip()
                if req:
                    explanation = await cluster.explain(req)
                    print(f"\n📋 路由决策:\n{explanation}")
                continue
            
            if not request:
                continue
            
            # 解释决策
            explanation = await cluster.explain(request)
            print(f"\n📋 路由决策:\n{explanation}")
            
            # 执行
            print("\n⏳ 执行中...")
            result = await cluster.execute(request)
            
            print(f"\n✅ 执行完成:")
            print(f"  状态: {'成功' if result.get('success') else '失败'}")
            print(f"  主Agent: {result['primary_agent']}")
            print(f"  复杂度: {result['complexity']}")
            print(f"  工作类型: {result['work_type']}")
            enablers = result.get('enabling_agents', [])
            print(f"  赋能角色: {', '.join(enablers) if enablers else '无'}")
            
            print_critic_review(result)
            if result.get('primary_result') and isinstance(result['primary_result'], dict):
                pr = result['primary_result']
                if pr.get('action'):
                    print(f"  执行动作: {pr['action']}")
                if pr.get('delegation_mode'):
                    print(f"  委派模式: ✓ ({pr.get('sub_tasks_completed', 0)} 个子任务)")
                    
        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n❌ 错误: {e}")


async def batch_mode(cluster: ClusterManager, requests: list):
    """批处理模式"""
    print(f"📦 批处理模式: {len(requests)} 个请求\n")
    
    results = []
    for i, req in enumerate(requests, 1):
        print(f"\n[{i}/{len(requests)}] 处理: {req[:50]}...")
        result = await cluster.execute(req)
        status = "✅" if result.get('success') else "❌"
        print(f"    {status} {result['primary_agent']} / {result['complexity']} / {result['work_type']}")
        print_critic_review(result)
        results.append(result)
    
    print(f"\n\n📊 批处理完成: {sum(1 for r in results if r.get('success'))}/{len(results)} 成功")


def main():
    parser = argparse.ArgumentParser(description="MICA Agent Cluster CLI")
    parser.add_argument('--batch', '-b', action='store_true', help='批处理模式')
    parser.add_argument('requests', nargs='*', help='请求内容（批处理模式）')
    args = parser.parse_args()
    
    cluster = ClusterManager()
    
    if args.batch:
        if not args.requests:
            print("错误: 批处理模式需要提供请求内容")
            sys.exit(1)
        asyncio.run(batch_mode(cluster, args.requests))
    else:
        asyncio.run(interactive_mode(cluster))


if __name__ == "__main__":
    main()
