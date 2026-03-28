"""
文生图服务 - AI 生成梦境图像
Dream Space - Image Generation Service
"""

import os
import httpx
from typing import Optional
from loguru import logger

class ImageService:
    """AI 图像生成服务"""

    def __init__(self, config: dict):
        self.config = config["image"]
        self.provider = self.config.get("provider", "openai")
        self.model = self.config.get("model", "dall-e-3")
        self.style = self.config.get("style", "dreamy")
        self.size = self.config.get("size", "1024x1024")
        self.output_dir = os.path.join(config["paths"]["output"], "images")
        os.makedirs(self.output_dir, exist_ok=True)

    async def generate_image(self, description: str, task_id: str, scene_index: int, style: str = "dreamy") -> str:
        """
        根据场景描述生成梦境风格图像，返回图像路径
        """
        os.makedirs(self.output_dir, exist_ok=True)
        output_path = os.path.join(self.output_dir, f"{task_id}_scene{scene_index}.png")

        logger.info(f"[IMG] 生成图像: {description[:40]}...")

        # 强化梦境风格提示词
        enhanced_prompt = self._enhance_prompt(description, style)

        if self.provider == "openai":
            image_url = await self._openai_image(enhanced_prompt)
        elif self.provider == "stable-diffusion":
            image_url = await self._stable_diffusion(enhanced_prompt)
        elif self.provider == "kling":
            image_url = await self._kling_image(enhanced_prompt)
        else:
            raise ValueError(f"不支持的图像提供商: {self.provider}")

        # 下载图像
        await self._download_image(image_url, output_path)
        logger.info(f"[IMG] 图像生成成功: {output_path}")

        return output_path

    def _enhance_prompt(self, description: str, style: str) -> str:
        """增强提示词，添加梦境风格"""
        style_suffixes = {
            "dreamy": "fantasy art, ethereal, soft lighting, dreamy atmosphere, cosmic, stars, moonlight, pastel colors, ultra detailed, 8k",
            "nightmare": "dark fantasy, horror, surreal, twisted, ominous lighting, red glow, distorted perspective, grotesque, ultra detailed, 8k",
            "surreal": "surrealism, Salvador Dali style, impossible architecture, melting clocks, dreamlike, surreal landscape, ultra detailed, 8k",
            "romantic": "romantic, soft pink and purple tones, heart-warming, flower petals, warm light, ethereal glow, beautiful, ultra detailed, 8k",
            "mysterious": "mysterious, ancient, arcane symbols, fog, hidden secrets, magical particles, moonlit, dark atmosphere, ultra detailed, 8k"
        }

        suffix = style_suffixes.get(style, style_suffixes["dreamy"])
        return f"{description}, {suffix}"

    async def _openai_image(self, prompt: str) -> str:
        """OpenAI DALL-E 生图"""
        try:
            from openai import OpenAI
            api_key = self.config.get("api_key", os.getenv("OPENAI_API_KEY"))
            client = OpenAI(api_key=api_key)
            response = client.images.generate(
                model=self.model,
                prompt=prompt,
                size=self.size,
                n=1
            )
            return response.data[0].url
        except Exception as e:
            logger.error(f"[IMG] OpenAI 生图失败: {e}")
            raise

    async def _stable_diffusion(self, prompt: str) -> str:
        """Stable Diffusion 生图（需要 Stable Diffusion API）"""
        # 实际项目中接入 Stable Diffusion API（如 RunDiffusion、CogView）
        logger.warning("[IMG] Stable Diffusion 需要配置 API，请使用 OpenAI DALL-E 或其他提供商")
        raise NotImplementedError("请配置 Stable Diffusion API")

    async def _kling_image(self, prompt: str) -> str:
        """Kling AI 生图（快手可灵）"""
        # 实际项目中接入快手 Kling AI
        logger.warning("[IMG] Kling AI 需要配置 API")
        raise NotImplementedError("请配置 Kling AI API")

    async def _download_image(self, url: str, output_path: str):
        """下载图像到本地"""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url)
            response.raise_for_status()
            with open(output_path, 'wb') as f:
                f.write(response.content)
