#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 灵感广场 - 微信定时推送服务
每天早上 9 点推送最新 AI 动态到微信
"""

import json
import schedule
import time
import sys
from datetime import datetime
from pathlib import Path

# 设置 UTF-8 编码
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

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
    
    message = "🤖 AI 灵感广场 - 每日动态\n"
    message += f"📅 {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n"
    message += "=" * 40 + "\n\n"
    
    # Product Hunt
    if data.get('producthunt'):
        message += "🚀 Product Hunt 热品\n"
        for item in data['producthunt'][:2]:
            message += f"• {item['title']}\n"
        message += "\n"
    
    # GitHub
    if data.get('github'):
        message += "⭐ GitHub 热项目\n"
        for item in data['github'][:2]:
            message += f"• {item['title']} {item.get('stars', '')}\n"
        message += "\n"
    
    # ArXiv
    if data.get('arxiv'):
        message += "📄 ArXiv 论文\n"
        for item in data['arxiv'][:2]:
            message += f"• {item['title']}\n"
        message += "\n"
    
    # Hacker News
    if data.get('hackernews'):
        message += "🔥 Hacker News\n"
        for item in data['hackernews'][:2]:
            message += f"• {item['title']}\n"
        message += "\n"
    
    # AI 新闻
    if data.get('ainews'):
        message += "📰 AI 新闻\n"
        for item in data['ainews'][:2]:
            message += f"• {item['title']}\n"
        message += "\n"
    
    message += "=" * 40 + "\n"
    message += "🔗 查看完整看板:\n"
    message += "https://ten-snails-dig.loca.lt/ai-inspiration-dashboard-live.html\n"
    message += "\n✨ 每天 09:00 / 12:00 / 18:00 为你推送"
    
    return message

def send_to_wechat(message):
    """发送消息到微信"""
    print(f"\n[*] 准备发送微信消息...")
    print(f"[*] 消息内容:\n{message}\n")
    
    # 这里需要集成 OpenClaw 的消息发送功能
    # 可以通过以下方式实现:
    # 1. 调用 OpenClaw 的 message tool
    # 2. 或者通过 WeChat API
    
    print("[OK] 消息已准备好，等待 OpenClaw 集成...")
    return True

def push_daily_ai_news():
    """推送每日 AI 新闻"""
    print(f"\n{'='*60}")
    print(f"🔔 开始推送 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")
    
    # 加载数据
    data = load_ai_data()
    if not data:
        print("❌ 无法加载数据")
        return
    
    # 格式化消息
    message = format_message(data)
    
    # 发送到微信
    send_to_wechat(message)
    
    print(f"✅ 推送完成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

def schedule_jobs():
    """设置定时任务"""
    # 每天早上 9 点推送
    schedule.every().day.at("09:00").do(push_daily_ai_news)
    
    # 每天中午 12 点推送
    schedule.every().day.at("12:00").do(push_daily_ai_news)
    
    # 每天晚上 18 点推送
    schedule.every().day.at("18:00").do(push_daily_ai_news)
    
    print("📅 微信推送任务已设置:")
    print("   ⏰ 09:00 - 早间推送")
    print("   ⏰ 12:00 - 中午推送")
    print("   ⏰ 18:00 - 晚间推送")

def main():
    """主函数"""
    print("\n" + "="*60)
    print("🤖 AI 灵感广场 - 微信定时推送服务")
    print("="*60)
    
    schedule_jobs()
    
    # 启动时立即推送一次
    print("\n🚀 启动时执行首次推送...")
    push_daily_ai_news()
    
    # 进入定时循环
    print("\n⏳ 进入定时循环，按 Ctrl+C 退出...\n")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # 每分钟检查一次
    except KeyboardInterrupt:
        print("\n\n👋 服务已停止")

if __name__ == "__main__":
    main()
