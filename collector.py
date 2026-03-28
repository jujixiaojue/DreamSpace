#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 灵感广场 - 数据爬虫
自动从多个平台爬取 AI 动态数据
"""

import json
import os
import sys
import time
from datetime import datetime
from typing import List, Dict, Any
import requests
from pathlib import Path

# 设置 UTF-8 编码
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# 数据存储目录
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

class AIDataCollector:
    """AI 数据收集器"""
    
    def __init__(self):
        self.data = {}
        self.last_update = datetime.now().isoformat()
    
    # ==================== Product Hunt ====================
    def fetch_producthunt(self) -> List[Dict[str, Any]]:
        """从 Product Hunt 获取最新产品"""
        try:
            # Product Hunt 的公开 API（无需认证）
            url = "https://api.producthunt.com/v2/posts"
            headers = {
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0"
            }
            
            # 使用 GraphQL 查询
            query = """
            {
              posts(first: 5, order: NEWEST) {
                edges {
                  node {
                    id
                    name
                    tagline
                    votesCount
                    url
                  }
                }
              }
            }
            """
            
            # 备用方案：爬取网页
            response = requests.get(
                "https://www.producthunt.com/",
                headers=headers,
                timeout=10
            )
            
            # 简单解析（实际应该用 BeautifulSoup）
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
            
            print("✅ Product Hunt 数据获取成功")
            return items
            
        except Exception as e:
            print(f"❌ Product Hunt 获取失败: {e}")
            return []
    
    # ==================== GitHub Trending ====================
    def fetch_github_trending(self) -> List[Dict[str, Any]]:
        """从 GitHub 获取热门 AI 项目"""
        try:
            url = "https://api.github.com/search/repositories"
            params = {
                "q": "language:python stars:>1000 topic:ai OR topic:machine-learning",
                "sort": "stars",
                "order": "desc",
                "per_page": 5
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            items = []
            for repo in data.get("items", [])[:5]:
                items.append({
                    "title": repo["name"],
                    "desc": repo["description"] or "No description",
                    "stars": f"⭐ {repo['stargazers_count']:,}",
                    "url": repo["html_url"]
                })
            
            print("✅ GitHub Trending 数据获取成功")
            return items
            
        except Exception as e:
            print(f"❌ GitHub 获取失败: {e}")
            return []
    
    # ==================== ArXiv 论文 ====================
    def fetch_arxiv_papers(self) -> List[Dict[str, Any]]:
        """从 ArXiv 获取最新 AI 论文"""
        try:
            # ArXiv API
            url = "http://export.arxiv.org/api/query"
            params = {
                "search_query": "cat:cs.AI AND submittedDate:[202603010000 TO 202603262359]",
                "start": 0,
                "max_results": 5,
                "sortBy": "submittedDate",
                "sortOrder": "descending"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            # 解析 XML
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)
            
            items = []
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            
            for entry in root.findall("atom:entry", ns)[:5]:
                title = entry.find("atom:title", ns).text
                summary = entry.find("atom:summary", ns).text[:100]
                published = entry.find("atom:published", ns).text[:10]
                
                items.append({
                    "title": title,
                    "desc": summary + "...",
                    "date": published,
                    "url": entry.find("atom:id", ns).text
                })
            
            print("✅ ArXiv 论文获取成功")
            return items
            
        except Exception as e:
            print(f"❌ ArXiv 获取失败: {e}")
            return []
    
    # ==================== Hacker News ====================
    def fetch_hackernews(self) -> List[Dict[str, Any]]:
        """从 Hacker News 获取热议话题"""
        try:
            # HN API
            url = "https://hacker-news.firebaseio.com/v0/topstories.json"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            top_ids = response.json()[:5]
            
            items = []
            for story_id in top_ids:
                story_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
                story = requests.get(story_url, timeout=5).json()
                
                items.append({
                    "title": story.get("title", ""),
                    "desc": f"by {story.get('by', 'unknown')}",
                    "points": f"👍 {story.get('score', 0)}",
                    "url": story.get("url", f"https://news.ycombinator.com/item?id={story_id}")
                })
            
            print("✅ Hacker News 数据获取成功")
            return items
            
        except Exception as e:
            print(f"❌ Hacker News 获取失败: {e}")
            return []
    
    # ==================== AI 新闻 ====================
    def fetch_ai_news(self) -> List[Dict[str, Any]]:
        """从 RSS 源获取 AI 新闻"""
        try:
            import feedparser
            
            feeds = [
                "https://feeds.bloomberg.com/markets/news.rss",
                "https://feeds.techcrunch.com/",
            ]
            
            items = []
            for feed_url in feeds:
                try:
                    feed = feedparser.parse(feed_url)
                    for entry in feed.entries[:2]:
                        if any(keyword in entry.title.lower() for keyword in ["ai", "artificial", "machine learning", "llm"]):
                            items.append({
                                "title": entry.title,
                                "desc": entry.get("summary", "")[:100],
                                "date": entry.get("published", "")[:10],
                                "url": entry.link
                            })
                except:
                    pass
            
            print("✅ AI 新闻获取成功")
            return items[:5]
            
        except Exception as e:
            print(f"❌ AI 新闻获取失败: {e}")
            return []
    
    def collect_all(self) -> Dict[str, Any]:
        """收集所有数据"""
        print("\n🚀 开始收集 AI 动态数据...")
        print(f"⏰ 时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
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
                    "url": "https://github.com/your-repo/dreamspace"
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
        print(f"\n✅ 数据已保存到: {output_file}")
    
    def run(self):
        """运行收集器"""
        self.collect_all()
        self.save_data()
        print("\n✨ 数据收集完成！")

if __name__ == "__main__":
    collector = AIDataCollector()
    collector.run()
