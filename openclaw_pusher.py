#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OpenClaw 定时推送配置
使用 OpenClaw 的 message tool 实现微信推送
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"

def load_ai_data():
    """加载 AI 数据"""
    data_file = DATA_DIR / "ai_data.json"
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

def format_message(data):
    """格式化推送消息"""
    if not data:
        return "暂无数据"
    
    lines = [
        "🤖 AI 灵感广场 - 每日动态",
        f"📅 {datetime.now().strftime('%Y年%m月%d日 %H:%M')}",
        "=" * 40,
        ""
    ]
    
    # Product Hunt
    if data.get('producthunt'):
        lines.append("🚀 Product Hunt 热品")
        for item in data['producthunt'][:2]:
            lines.append(f"• {item['title']}")
        lines.append("")
    
    # GitHub
    if data.get('github'):
        lines.append("⭐ GitHub 每日新增 Star 排行")
        for item in data['github'][:3]:
            growth = item.get('growth', '')
            lines.append(f"• {item['title']} {growth}")
        lines.append("")
    
    # ArXiv
    if data.get('arxiv'):
        lines.append("📄 ArXiv 论文")
        for item in data['arxiv'][:2]:
            lines.append(f"• {item['title']}")
        lines.append("")
    
    # Hacker News
    if data.get('hackernews'):
        lines.append("🔥 Hacker News")
        for item in data['hackernews'][:2]:
            lines.append(f"• {item['title']}")
        lines.append("")
    
    # AI 新闻
    if data.get('ainews'):
        lines.append("📰 AI 新闻")
        for item in data['ainews'][:2]:
            lines.append(f"• {item['title']}")
        lines.append("")
    
    lines.extend([
        "=" * 40,
        "🔗 查看完整看板:",
        "https://ten-snails-dig.loca.lt/ai-inspiration-dashboard-live.html",
        "",
        "✨ 每天 09:00 / 12:00 / 18:00 为你推送"
    ])
    
    return "\n".join(lines)

def send_via_openclaw(message):
    """通过 OpenClaw 发送消息"""
    print(f"[*] 通过 OpenClaw 发送消息...")
    
    # 构建 OpenClaw 命令
    # 这里使用 sessions_send 或 message tool
    cmd = [
        sys.executable, "-c",
        f"""
import sys
sys.path.insert(0, 'D:\\\\Program Files\\\\QClaw\\\\resources\\\\openclaw')
from openclaw import message

# 发送消息到微信
message(
    action='send',
    channel='weixin',
    message='''{message}'''
)
"""
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("[OK] 消息已发送")
            return True
        else:
            print(f"[!] 发送失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"[!] 错误: {e}")
        return False

def push_ai_news():
    """推送 AI 新闻"""
    print(f"\n{'='*60}")
    print(f"🔔 AI 灵感广场 - 定时推送")
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    # 加载数据
    data = load_ai_data()
    if not data:
        print("❌ 无法加载数据")
        return False
    
    # 格式化消息
    message = format_message(data)
    
    # 打印消息预览
    print("[*] 消息预览:")
    print(message)
    print("\n")
    
    # 发送消息
    return send_via_openclaw(message)

if __name__ == "__main__":
    push_ai_news()
