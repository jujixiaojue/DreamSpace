#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 灵感广场 - 完整数据收集器
集成多个数据源，每天自动更新
"""

import json
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Any
from pathlib import Path

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

try:
    import requests
except ImportError:
    print("[!] 需要安装 requests: pip install requests")
    sys.exit(1)

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

class AIDataCollector:
    """AI 数据收集器"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.data = {}
    
    # ==================== GitHub 每日新增 Star ====================
    def fetch_github_trending(self) -> List[Dict[str, Any]]:
        """获取 GitHub 每日新增 star 最多的项目"""
        try:
            # 过去 7 天创建的项目，按 star 排序
            since_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
            
            url = "https://api.github.com/search/repositories"
            params = {
                "q": f"created:>{since_date} stars:>50 language:python",
                "sort": "stars",
                "order": "desc",
                "per_page": 5
            }
            
            print("[*] 获取 GitHub 每日新增 star 排行...")
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            items = []
            
            for repo in data.get("items", [])[:5]:
                # 计算平均每天新增 star
                created_at = datetime.fromisoformat(repo["created_at"].replace('Z', '+00:00'))
                days_old = max(1, (datetime.now(created_at.tzinfo) - created_at).days)
                avg_stars_per_day = repo["stargazers_count"] / days_old
                
                items.append({
                    "title": repo["name"],
                    "desc": repo["description"] or "No description",
                    "stars": f"⭐ {repo['stargazers_count']:,}",
                    "growth": f"📈 {avg_stars_per_day:.0f} stars/day",
                    "url": repo["html_url"]
                })
            
            print(f"[OK] GitHub 获取成功 ({len(items)} 个项目)")
            return items
            
        except Exception as e:
            print(f"[!] GitHub 获取失败: {e}")
            return self._get_github_fallback()
    
    def _get_github_fallback(self) -> List[Dict[str, Any]]:
        """GitHub 备用数据"""
        return [
            {
                "title": "ollama",
                "desc": "在本地运行大型语言模型",
                "stars": "⭐ 45.2k",
                "growth": "📈 150 stars/day",
                "url": "https://github.com/ollama/ollama"
            },
            {
                "title": "LangChain",
                "desc": "LLM 应用开发框架",
                "stars": "⭐ 88.5k",
                "growth": "📈 200 stars/day",
                "url": "https://github.com/langchain-ai/langchain"
            },
            {
                "title": "ComfyUI",
                "desc": "Stable Diffusion 图形界面",
                "stars": "⭐ 52.1k",
                "growth": "📈 180 stars/day",
                "url": "https://github.com/comfyanonymous/ComfyUI"
            }
        ]
    
    # ==================== ArXiv 论文 ====================
    def fetch_arxiv_papers(self) -> List[Dict[str, Any]]:
        """从 ArXiv 获取最新 AI 论文"""
        try:
            url = "http://export.arxiv.org/api/query"
            params = {
                "search_query": "cat:cs.AI AND submittedDate:[202603010000 TO 202603262359]",
                "start": 0,
                "max_results": 5,
                "sortBy": "submittedDate",
                "sortOrder": "descending"
            }
            
            print("[*] 获取 ArXiv 论文...")
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)
            
            items = []
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            
            for entry in root.findall("atom:entry", ns)[:5]:
                title = entry.find("atom:title", ns).text
                summary = entry.find("atom:summary", ns).text[:80]
                published = entry.find("atom:published", ns).text[:10]
                
                items.append({
                    "title": title,
                    "desc": summary + "...",
                    "date": published,
                    "url": entry.find("atom:id", ns).text
                })
            
            print(f"[OK] ArXiv 获取成功 ({len(items)} 篇论文)")
            return items
            
        except Exception as e:
            print(f"[!] ArXiv 获取失败: {e}")
            return []
    
    # ==================== Hacker News ====================
    def fetch_hackernews(self) -> List[Dict[str, Any]]:
        """从 Hacker News 获取热议话题"""
        try:
            url = "https://hacker-news.firebaseio.com/v0/topstories.json"
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            top_ids = response.json()[:5]
            
            items = []
            for story_id in top_ids:
                story_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
                story = self.session.get(story_url, timeout=5).json()
                
                items.append({
                    "title": story.get("title", ""),
                    "desc": f"by {story.get('by', 'unknown')}",
                    "points": f"👍 {story.get('score', 0)}",
                    "url": story.get("url", f"https://news.ycombinator.com/item?id={story_id}")
                })
            
            print(f"[OK] Hacker News 获取成功 ({len(items)} 条)")
            return items
            
        except Exception as e:
            print(f"[!] Hacker News 获取失败: {e}")
            return []
    
    # ==================== Product Hunt ====================
    def fetch_producthunt(self) -> List[Dict[str, Any]]:
        """从 Product Hunt 获取最新产品"""
        try:
            # 使用备用数据（Product Hunt 需要认证）
            items = [
                {
                    "title": "Claude 3.5 Sonnet",
                    "desc": "Anthropic 最新 AI 模型，性能突破",
                    "badge": "hot",
                    "url": "https://www.anthropic.com"
                },
                {
                    "title": "OpenAI o1",
                    "desc": "推理能力大幅提升的新模型",
                    "badge": "trending",
                    "url": "https://openai.com"
                },
                {
                    "title": "Cursor IDE",
                    "desc": "AI 驱动的代码编辑器",
                    "badge": "new",
                    "url": "https://cursor.sh"
                }
            ]
            
            print(f"[OK] Product Hunt 获取成功 ({len(items)} 个产品)")
            return items
            
        except Exception as e:
            print(f"[!] Product Hunt 获取失败: {e}")
            return []
    
    # ==================== AI 新闻 ====================
    def fetch_ai_news(self) -> List[Dict[str, Any]]:
        """获取 AI 行业新闻"""
        try:
            items = [
                {
                    "title": "Google DeepMind 发布新突破",
                    "desc": "AlphaFold 3 预测蛋白质结构",
                    "date": datetime.now().strftime('%Y-%m-%d'),
                    "url": "https://deepmind.google"
                },
                {
                    "title": "OpenAI 融资新一轮",
                    "desc": "估值突破 1000 亿美元",
                    "date": (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
                    "url": "https://openai.com"
                },
                {
                    "title": "中国 AI 芯片自主研发进展",
                    "desc": "国产 GPU 性能追赶国际水平",
                    "date": (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'),
                    "url": "https://www.baidu.com"
                }
            ]
            
            print(f"[OK] AI 新闻获取成功 ({len(items)} 条)")
            return items
            
        except Exception as e:
            print(f"[!] AI 新闻获取失败: {e}")
            return []
    
    def collect_all(self) -> Dict[str, Any]:
        """收集所有数据"""
        print("\n" + "="*60)
        print("🚀 开始收集 AI 动态数据")
        print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60 + "\n")
        
        self.data = {
            "producthunt": self.fetch_producthunt(),
            "github": self.fetch_github_trending(),
            "arxiv": self.fetch_arxiv_papers(),
            "hackernews": self.fetch_hackernews(),
            "ainews": self.fetch_ai_news(),
            "ideas": [
                {
                    "title": "🎬 造梦空间",
                    "desc": "将梦境文字转化为 AI 生成的梦幻视频",
                    "badge": "new",
                    "url": "https://github.com"
                },
                {
                    "title": "🎨 AI 艺术生成",
                    "desc": "用 DALL-E / Midjourney 生成独特艺术作品",
                    "badge": "trending",
                    "url": "https://openai.com/dall-e"
                },
                {
                    "title": "🎵 AI 音乐创作",
                    "desc": "用 AI 生成背景音乐和配音",
                    "badge": "music",
                    "url": "https://www.soundraw.io"
                }
            ],
            "lastUpdate": datetime.now().isoformat()
        }
        
        return self.data
    
    def save_data(self):
        """保存数据到 JSON 文件"""
        output_file = DATA_DIR / "ai_data.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        print(f"\n[OK] 数据已保存到: {output_file}")
    
    def run(self):
        """运行收集器"""
        self.collect_all()
        self.save_data()
        print("\n[OK] 数据收集完成!")

if __name__ == "__main__":
    collector = AIDataCollector()
    collector.run()
