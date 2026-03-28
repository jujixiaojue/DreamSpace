"""
TTS 服务 - 文字转语音
Dream Space - Text-to-Speech Service
"""

import os
import asyncio
from typing import Optional
from loguru import logger

class TTSService:
    """文字转语音服务"""

    def __init__(self, config: dict):
        self.config = config["tts"]
        self.provider = self.config.get("provider", "edge")
        self.voice = self.config.get("voice", "zh-CN-XiaoxiaoNeural")
        self.rate = self.config.get("rate", "+0%")
        self.pitch = self.config.get("pitch", "+0Hz")
        self.output_dir = config["paths"]["audios"]

    async def generate_speech(self, text: str, task_id: str, scene_index: int = 0, voice: Optional[str] = None) -> str:
        """
        将文字转为语音，返回音频文件路径
        """
        os.makedirs(self.output_dir, exist_ok=True)
        output_path = os.path.join(self.output_dir, f"{task_id}_scene{scene_index}.mp3")

        logger.info(f"[TTS] 生成配音: {text[:30]}... → {output_path}")

        if self.provider == "edge":
            await self._edge_tts(text, output_path, voice or self.voice)
        elif self.provider == "openai":
            await self._openai_tts(text, output_path)
        else:
            raise ValueError(f"不支持的 TTS 提供商: {self.provider}")

        return output_path

    async def _edge_tts(self, text: str, output_path: str, voice: str):
        """Edge TTS（微软Azure语音服务，免费额度内可用）"""
        try:
            import edge_tts
            communicate = edge_tts.Communicate(
                text,
                voice,
                rate=self.rate,
                pitch=self.pitch
            )
            await communicate.save(output_path)
            logger.info(f"[TTS] Edge TTS 生成成功: {output_path}")
        except ImportError:
            logger.warning("[TTS] edge-tts 未安装，使用占位音频")
            self._create_placeholder_audio(output_path)

    async def _openai_tts(self, text: str, output_path: str):
        """OpenAI TTS"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.config.get("api_key", os.getenv("OPENAI_API_KEY")))
            response = client.audio.speech.create(
                model="tts-1",
                voice="alloy",
                input=text
            )
            response.stream_to_file(output_path)
            logger.info(f"[TTS] OpenAI TTS 生成成功: {output_path}")
        except Exception as e:
            logger.error(f"[TTS] OpenAI TTS 失败: {e}")
            self._create_placeholder_audio(output_path)

    def _create_placeholder_audio(self, output_path: str):
        """创建占位音频（用于测试）"""
        # 创建1秒静音的 MP3（实际项目用 pydub 生成）
        import struct
        # 简化的 MP3 头 + 静音帧
        with open(output_path, 'wb') as f:
            f.write(b'\xFF\xFB\x90\x00')  # MP3 frame header (silent)
            f.write(b'\x00' * 1000)  # Silent data

    def get_available_voices(self) -> list:
        """获取可选音色列表"""
        return [
            # 中文
            {"id": "zh-CN-XiaoxiaoNeural", "name": "晓晓（女声）", "lang": "zh-CN"},
            {"id": "zh-CN-YunxiNeural", "name": "云希（男声）", "lang": "zh-CN"},
            {"id": "zh-CN-XiaoyiNeural", "name": "小艺（女声）", "lang": "zh-CN"},
            {"id": "zh-CN-YunyangNeural", "name": "云扬（男声）", "lang": "zh-CN"},
            # 英文
            {"id": "en-US-JennyNeural", "name": "Jenny（女声）", "lang": "en-US"},
            {"id": "en-US-GuyNeural", "name": "Guy（男声）", "lang": "en-US"},
            {"id": "en-US-EmmaNeural", "name": "Emma（女声）", "lang": "en-US"},
        ]
