#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub 每日新增 Star 排行榜爬虫
获取每天新增 star 数最多的项目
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

class GitHubTrendingCollector:
    """GitHub 每日趋势收集器"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_trending_repos(self, language: str = "", since: str = "daily") -> List[Dict[str, Any]]:
        """
        从 GitHub Trending 页面获取趋势项目
        
        Args:
            language: 编程语言 (python, javascript, go 等)
            since: 时间范围 (daily, weekly, monthly)
        
        Returns:
            项目列表
        """
        try:
            # GitHub Trending 页面
            url = "https://github.com/trending"
            params = {
                "since": since,
                "spoken_language_code": ""
            }
            
            if language:
                params["spoken_language_code"] = language
            
            print(f"[*] 获取 GitHub Trending ({since})...")
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            # 简单的 HTML 解析
            html = response.text
            
            # 使用正则表达式提取项目信息
            import re
            
            items = []
            
            # 匹配项目行
            pattern = r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>\s*([^<]+)\s*</a>'
            matches = re.finditer(pattern, html)
            
            for match in matches:
                repo_url = match.group(1).strip()
                repo_name = match.group(2).strip()
                
                if repo_url.startswith('/'):
                    repo_url = 'https://github.com' + repo_url
                
                items.append({
                    "title": repo_name,
                    "url": repo_url,
                    "desc": f"GitHub 每日趋势项目"
                })
            
            print(f"[OK] 获取到 {len(items)} 个项目")
            return items[:5]
            
        except Exception as e:
            print(f"[!] GitHub Trending 获取失败: {e}")
            return []
    
    def fetch_github_api_trending(self) -> List[Dict[str, Any]]:
        """
        使用 GitHub API 获取每日新增 star 最多的项目
        
        Returns:
            项目列表 (包含新增 star 数)
        """
        try:
            # 计算时间范围 (过去 1 天)
            since_date = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
            
            # GitHub API 搜索
            url = "https://api.github.com/search/repositories"
            params = {
                "q": f"stars:>100 created:>{since_date} language:python",
                "sort": "stars",
                "order": "desc",
                "per_page": 5
            }
            
            print(f"[*] 查询过去 24 小时新增 star 最多的项目...")
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            items = []
            
            for repo in data.get("items", [])[:5]:
                items.append({
                    "title": repo["name"],
                    "desc": repo["description"] or "No description",
                    "stars": f"⭐ {repo['stargazers_count']:,}",
                    "new_stars": f"📈 +{repo.get('watchers_count', 0)}",
                    "url": repo["html_url"],
                    "language": repo.get("language", "Unknown")
                })
            
            print(f"[OK] 获取到 {len(items)} 个项目")
            return items
            
        except Exception as e:
            print(f"[!] GitHub API 获取失败: {e}")
            return []
    
    def fetch_github_search_by_date(self) -> List[Dict[str, Any]]:
        """
        按创建日期搜索，找出最新创建且 star 增长快的项目
        """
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
            
            print(f"[*] 查询过去 7 天新创建的热门项目...")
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
                    "url": repo["html_url"],
                    "language": repo.get("language", "Unknown")
                })
            
            print(f"[OK] 获取到 {len(items)} 个项目")
            return items
            
        except Exception as e:
            print(f"[!] GitHub 搜索失败: {e}")
            return []
    
    def collect(self) -> List[Dict[str, Any]]:
        """收集所有数据"""
        print("\n" + "="*60)
        print("📊 GitHub 每日新增 Star 排行榜")
        print("="*60 + "\n")
        
        # 优先使用 API 方式（更准确）
        items = self.fetch_github_search_by_date()
        
        if not items:
            # 备用方案：爬取 Trending 页面
            items = self.fetch_trending_repos(since="daily")
        
        return items

def main():
    collector = GitHubTrendingCollector()
    items = collector.collect()
    
    print("\n" + "="*60)
    print("📈 今日 GitHub 热门新项目")
    print("="*60 + "\n")
    
    for i, item in enumerate(items, 1):
        print(f"{i}. {item['title']}")
        print(f"   {item['desc']}")
        print(f"   {item.get('stars', '')} {item.get('growth', item.get('new_stars', ''))}")
        print(f"   🔗 {item['url']}\n")

if __name__ == "__main__":
    main()
