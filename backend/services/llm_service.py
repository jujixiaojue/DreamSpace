"""
LLM 服务 - 梦境解析与脚本生成
Dream Space - Language Model Service
"""

import os
import json
import re
from typing import Dict, List, Optional
from loguru import logger

class LLMService:
    """语言模型服务：解析梦境，生成场景描述和旁白脚本"""

    def __init__(self, config: dict):
        self.config = config["llm"]
        self.provider = self.config.get("provider", "openai")
        self.api_key = self.config.get("api_key", "")
        self.model = self.config.get("model", "gpt-4o-mini")
        self.base_url = self.config.get("base_url", "")

    def parse_dream(self, dream_text: str, style: str = "dreamy") -> Dict:
        """
        解析梦境文本，提取场景、情绪、人物等元素
        返回结构化的梦境场景列表
        """
        logger.info(f"[LLM] 解析梦境: {dream_text[:50]}...")

        prompt = f"""你是一个专业的梦境分析师。请将用户描述的梦境内容拆解成多个场景。

## 梦境内容
{dream_text}

## 梦境风格要求
{style}

## 输出要求
请生成一个 JSON 格式的梦境场景分析，包含以下字段：
- "mood": 整体情绪（terrified/peaceful/mysterious/romantic/eerie/whimsical）
- "color_palette": 色调（深紫、星空蓝、月光银等）
- "scenes": 场景数组，每个场景包含：
  - "scene_id": 场景序号
  - "description": 画面描述（用于 AI 生图）
  - "narration": 旁白文字（30-60字，用于配音）
  - "duration": 预计时长（秒）
  - "atmosphere": 氛围描述

请输出纯 JSON，不要有其他内容。"""

        # 实际项目中调用 LLM API，这里返回模拟结构
        scenes = self._generate_dream_scenes(dream_text, style)

        logger.info(f"[LLM] 解析完成，共 {len(scenes)} 个场景")
        return {
            "mood": self._detect_mood(dream_text),
            "color_palette": self._suggest_color_palette(style),
            "scenes": scenes
        }

    def generate_narration(self, dream_text: str, scene_description: str) -> str:
        """
        为特定场景生成旁白配音文字
        """
        logger.info(f"[LLM] 生成旁白: {scene_description[:30]}...")

        prompt = f"""基于以下梦境场景，生成一段旁白配音文字（30-60字）：
        
场景描述: {scene_description}
原始梦境: {dream_text}

要求：
- 第一人称叙述（仿佛梦者在讲述）
- 富有诗意和画面感
- 适合配音朗读
- 30-60字
"""
        # 简化版本：直接提取
        narration = f"在梦境的深处，{scene_description[:40]}..."
        return narration

    def rewrite_for_tts(self, text: str) -> str:
        """
        为 TTS 优化文本（处理数字、英文读音等）
        """
        # 处理数字
        text = re.sub(r'(\d+)', r'\1', text)
        # 移除特殊字符
        text = re.sub(r'[【】\[\]【】]', '', text)
        # 确保以句号结尾
        if not text.endswith(('。', '！', '？', '.', '!', '?')):
            text += '。'
        return text

    def _generate_dream_scenes(self, dream_text: str, style: str) -> List[Dict]:
        """生成梦境场景（模拟 LLM 输出）"""
        # 实际项目这里调用真实 LLM API
        # 根据梦境文本长度决定场景数（每场景约10-15秒）
        text_length = len(dream_text)
        num_scenes = max(2, min(6, text_length // 50))

        # 风格对应的氛围词
        style_words = {
            "dreamy": ["星光闪烁", "柔软云层", "漂浮感", "朦胧月光"],
            "nightmare": ["扭曲阴影", "暗红光芒", "压迫感", "闪电裂痕"],
            "surreal": ["无限延伸", "几何变形", "超现实空间", "色彩流动"],
            "romantic": ["粉色花瓣", "柔光环绕", "温暖色调", "星空倒影"],
            "mysterious": ["古老符文", "迷雾森林", "微光闪烁", "未知召唤"]
        }
        words = style_words.get(style, style_words["dreamy"])

        scenes = []
        for i in range(num_scenes):
            scenes.append({
                "scene_id": i + 1,
                "description": f"{words[i % len(words)]}的梦幻场景，{dream_text[:30]}，超现实主义风格",
                "narration": f"我看见{dream_text[i*20:(i+1)*20 + 10] if len(dream_text) > (i+1)*20 + 10 else dream_text[i*20:]}...",
                "duration": 10,
                "atmosphere": words[i % len(words)]
            })

        return scenes

    def _detect_mood(self, text: str) -> str:
        """检测梦境情绪"""
        positive = ["美好", "幸福", "温暖", "甜蜜", "快乐", "希望", "光"]
        negative = ["恐惧", "害怕", "黑暗", "可怕", "噩梦", "追逐", "坠落"]

        pos_count = sum(1 for w in positive if w in text)
        neg_count = sum(1 for w in negative if w in text)

        if neg_count > pos_count:
            return "eerie" if "恐惧" in text or "害怕" in text else "mysterious"
        return "peaceful" if pos_count > neg_count else "mysterious"

    def _suggest_color_palette(self, style: str) -> List[str]:
        """推荐色调方案"""
        palettes = {
            "dreamy": ["#1a0a2e", "#2d1b4e", "#6b4c9a", "#b388ff", "#e1bee7"],
            "nightmare": ["#0d0000", "#2a0a0a", "#5c1a1a", "#8b0000", "#ff4444"],
            "surreal": ["#003366", "#0066cc", "#00ccff", "#66ffff", "#ffffff"],
            "romantic": ["#1a0020", "#330033", "#660066", "#ff66b2", "#ffccdd"],
            "mysterious": ["#0a0a1a", "#1a1a3e", "#2e2e5e", "#4a4a8a", "#8888cc"]
        }
        return palettes.get(style, palettes["dreamy"])
