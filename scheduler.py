#!/usr/bin/env python3
"""
AI 灵感广场 - 定时更新服务
每天自动更新数据
"""

import schedule
import time
import subprocess
import sys
from datetime import datetime
from pathlib import Path

COLLECTOR_SCRIPT = Path(__file__).parent / "collector.py"

def run_collector():
    """运行数据收集器"""
    print(f"\n{'='*60}")
    print(f"🔄 开始定时更新 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")
    
    try:
        result = subprocess.run(
            [sys.executable, str(COLLECTOR_SCRIPT)],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        print(result.stdout)
        if result.stderr:
            print(f"⚠️ 警告: {result.stderr}")
        
        print(f"\n✅ 更新完成 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
    except subprocess.TimeoutExpired:
        print("❌ 更新超时")
    except Exception as e:
        print(f"❌ 更新失败: {e}")

def schedule_jobs():
    """设置定时任务"""
    # 每天早上 8 点更新
    schedule.every().day.at("08:00").do(run_collector)
    
    # 每天中午 12 点更新
    schedule.every().day.at("12:00").do(run_collector)
    
    # 每天晚上 20 点更新
    schedule.every().day.at("20:00").do(run_collector)
    
    print("📅 定时任务已设置:")
    print("   ⏰ 08:00 - 早间更新")
    print("   ⏰ 12:00 - 中午更新")
    print("   ⏰ 20:00 - 晚间更新")

def main():
    """主函数"""
    print("\n" + "="*60)
    print("🤖 AI 灵感广场 - 定时更新服务")
    print("="*60)
    
    schedule_jobs()
    
    # 启动时立即运行一次
    print("\n🚀 启动时执行首次更新...")
    run_collector()
    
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
