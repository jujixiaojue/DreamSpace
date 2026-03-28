#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 灵感广场 - 简化版数据收集器
"""

import json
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
DATA_DIR.mkdir(exist_ok=True)

def generate_data():
    """生成测试数据"""
    data = {
        "producthunt": [
            {"title": "Claude 3.5 Sonnet", "desc": "Anthropic 最新 AI 模型，性能突破", "badge": "hot", "url": "https://www.anthropic.com"},
            {"title": "OpenAI o1", "desc": "推理能力大幅提升的新模型", "badge": "trending", "url": "https://openai.com"},
            {"title": "Cursor IDE", "desc": "AI 驱动的代码编辑器", "badge": "new", "url": "https://cursor.sh"}
        ],
        "github": [
            {"title": "ollama", "desc": "在本地运行大型语言模型", "stars": "⭐ 45.2k", "url": "https://github.com/ollama/ollama"},
            {"title": "LangChain", "desc": "LLM 应用开发框架", "stars": "⭐ 88.5k", "url": "https://github.com/langchain-ai/langchain"},
            {"title": "ComfyUI", "desc": "Stable Diffusion 图形界面", "stars": "⭐ 52.1k", "url": "https://github.com/comfyanonymous/ComfyUI"}
        ],
        "arxiv": [
            {"title": "Scaling Laws for Neural Language Models", "desc": "深度学习模型扩展规律研究", "date": "2026-03-25", "url": "https://arxiv.org"},
            {"title": "Attention Is All You Need", "desc": "Transformer 架构基础论文", "date": "2026-03-24", "url": "https://arxiv.org"},
            {"title": "Vision Transformers", "desc": "计算机视觉中的 Transformer 应用", "date": "2026-03-23", "url": "https://arxiv.org"}
        ],
        "hackernews": [
            {"title": "Show HN: 我用 AI 构建了一个完整的 SaaS", "desc": "从想法到上线只用了 2 周", "points": "👍 1.2k", "url": "https://news.ycombinator.com"},
            {"title": "AI 模型的真实成本分析", "desc": "训练和推理成本的详细计算", "points": "👍 856", "url": "https://news.ycombinator.com"},
            {"title": "开源 LLM 对比评测", "desc": "Llama vs Mistral vs Qwen 性能对比", "points": "👍 723", "url": "https://news.ycombinator.com"}
        ],
        "ainews": [
            {"title": "Google DeepMind 发布新突破", "desc": "AlphaFold 3 预测蛋白质结构", "date": "2026-03-25", "url": "https://deepmind.google"},
            {"title": "OpenAI 融资新一轮", "desc": "估值突破 1000 亿美元", "date": "2026-03-24", "url": "https://openai.com"},
            {"title": "中国 AI 芯片自主研发进展", "desc": "国产 GPU 性能追赶国际水平", "date": "2026-03-23", "url": "https://www.baidu.com"}
        ],
        "ideas": [
            {"title": "🎬 造梦空间", "desc": "将梦境文字转化为 AI 生成的梦幻视频", "badge": "new", "url": "https://github.com"},
            {"title": "🎨 AI 艺术生成", "desc": "用 DALL-E / Midjourney 生成独特艺术作品", "badge": "trending", "url": "https://openai.com/dall-e"},
            {"title": "🎵 AI 音乐创作", "desc": "用 AI 生成背景音乐和配音", "badge": "music", "url": "https://www.soundraw.io"}
        ],
        "lastUpdate": datetime.now().isoformat()
    }
    
    return data

def save_data(data):
    """保存数据"""
    output_file = DATA_DIR / "ai_data.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[OK] Data saved to {output_file}")

if __name__ == "__main__":
    print("[*] Generating AI data...")
    data = generate_data()
    save_data(data)
    print("[OK] Done!")
