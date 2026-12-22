"""
MICA Agent Cluster - MCP Server Entry Point
Flask-based backend for MICA cluster (future use).
Currently the frontend calls MiniMax API directly.

Run: python mcp_server.py
"""
import os, sys, logging
from flask import Flask, request, jsonify
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger('mica_server')

app = Flask(__name__)

# ── Mock task decomposition (fallback when LLM unavailable) ─────
FALLBACK_RESPONSES = {
    'review': {
        'keywords': ['诤言', '挑刺', '质疑', '审稿', '审查', '逻辑漏洞', '主旨漂移', '立场错位', 'critique'],
        'work_type': 'M',
        'agents': [
            {'id': 'lighthouse', 'task': '核对审查材料和原始要求，判断如何处理反馈'},
            {'id': 'critic', 'task': '独立质疑关键假设、论据和权责边界，给出可核实的追问'}
        ]
    },
    'planning': {
        'keywords': ['计划', '策划', '安排', '准备'],
        'work_type': 'C',
        'agents': [
            {'id': 'planner', 'task': '制定执行计划：时间表、关键节点、责任人'},
            {'id': 'craftsman', 'task': '拆解任务为可执行步骤'},
            {'id': 'butler', 'task': '协调所需资源和后勤支持'}
        ]
    },
    'creative': {
        'keywords': ['创意', '想法', '设计', '创新'],
        'work_type': 'I',
        'agents': [
            {'id': 'magician', 'task': '发散思维，提出3个创意方向'},
            {'id': 'guide', 'task': '评估创意的可行性和风险'},
            {'id': 'experience_artist', 'task': '从用户体验角度优化方案'}
        ]
    },
    'emergency': {
        'keywords': ['紧急', '马上', '立即', '危机'],
        'work_type': 'A',
        'agents': [
            {'id': 'superhero', 'task': '立即响应，快速制定应急方案'},
            {'id': 'lighthouse', 'task': '评估影响范围，准备备选方案'},
            {'id': 'operator', 'task': '协调资源，确保执行到位'}
        ]
    },
    'default': {
        'work_type': 'C',
        'agents': [
            {'id': 'craftsman', 'task': '分析任务，制定执行计划'},
            {'id': 'planner', 'task': '协调各环节，确保顺利推进'},
            {'id': 'lighthouse', 'task': '监控风险，保障稳定运行'}
        ]
    }
}

def fallback_decompose(text):
    """Simple keyword-based fallback decomposition."""
    text_lower = text.lower()
    for category, resp in FALLBACK_RESPONSES.items():
        if category == 'default':
            continue
        for kw in resp.get('keywords', []):
            if kw in text_lower:
                return {**resp, 'summary': text[:20] + ('...' if len(text) > 20 else '')}
    resp = FALLBACK_RESPONSES['default']
    return {**resp, 'summary': text[:20] + ('...' if len(text) > 20 else '')}


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'mica-cluster', 'time': datetime.now().isoformat()})


@app.route('/api/decompose', methods=['POST'])
def decompose():
    """
    Task decomposition endpoint.
    POST body: {"task": "用户任务描述"}
    Returns: {"work_type": "M|I|C|A", "summary": "...", "agents": [...]}
    """
    data = request.get_json()
    if not data or 'task' not in data:
        return jsonify({'error': 'Missing task field'}), 400

    task = data['task'].strip()
    if not task:
        return jsonify({'error': 'Empty task'}), 400

    logger.info(f'Decomposing task: {task[:50]}...')

    # TODO: Call LLM (MiniMax API) here when backend is ready
    # For now, use keyword-based fallback
    result = fallback_decompose(task)
    logger.info(f'Result: {result}')

    return jsonify(result)


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get conversation history (in-memory, for demo)."""
    return jsonify({'history': [], 'note': 'History stored in browser localStorage'})


if __name__ == '__main__':
    port = int(os.environ.get('MICA_PORT', 5188))
    logger.info(f'Starting MICA server on port {port}')
    app.run(host='0.0.0.0', port=port, debug=False)
