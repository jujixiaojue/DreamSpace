"""
视频合成服务 - FFmpeg 图像序列 → 视频
Dream Space - Video Synthesis Service
"""

import os
import asyncio
import subprocess
from typing import List
from loguru import logger

class VideoService:
    """视频合成服务：图像 + 音频 + 字幕 → 最终视频"""

    def __init__(self, config: dict):
        self.config = config["video"]
        self.fps = self.config.get("fps", 24)
        self.resolution = self.config.get("resolution", "1080x1920")
        self.codec = self.config.get("codec", "libx264")
        self.bitrate = self.config.get("bitrate", "8M")
        self.transition_duration = self.config.get("transition_duration", 2)
        self.output_dir = config["paths"]["output"]

    async def generate_video(
        self,
        task_id: str,
        image_paths: List[str],
        audio_paths: List[str],
        subtitle_path: str = None,
        total_duration: float = 60.0
    ) -> str:
        """
        将图像序列和音频合成为视频
        """
        os.makedirs(self.output_dir, exist_ok=True)
        output_path = os.path.join(self.output_dir, f"{task_id}.mp4")

        logger.info(f"[VIDEO] 开始合成视频: {output_path}")
        logger.info(f"[VIDEO] 图像: {len(image_paths)} 张 | 音频: {len(audio_paths)} 个")

        if not image_paths:
            raise ValueError("没有图像文件，无法生成视频")

        # 创建临时文件列表
        images_list = os.path.join(self.output_dir, f"{task_id}_images.txt")
        with open(images_list, "w") as f:
            for img in image_paths:
                # 每张图持续时间（秒）
                f.write(f"file '{img}'\n")
                f.write(f"duration {total_duration / len(image_paths):.2f}\n")

        try:
            await self._ffmpeg_compose(
                images_list,
                audio_paths,
                subtitle_path,
                output_path,
                total_duration
            )
            logger.info(f"[VIDEO] ✅ 视频合成完成: {output_path}")
        except Exception as e:
            logger.error(f"[VIDEO] 合成失败: {e}")
            # 创建占位视频
            await self._create_placeholder_video(output_path, total_duration)

        return output_path

    async def _ffmpeg_compose(
        self,
        images_list: str,
        audio_paths: List[str],
        subtitle_path: str,
        output_path: str,
        duration: float
    ):
        """使用 FFmpeg 合成"""

        # 1. 图像 → 视频片段
        temp_video = os.path.join(self.output_dir, "temp_video.mp4")
        cmd_images = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", images_list,
            "-vf", f"scale={self.resolution}:force_original_aspect_ratio=decrease,pad={self.resolution}:(ow-iw)/2:(oh-ih)/2,fps={self.fps}",
            "-c:v", self.codec,
            "-pix_fmt", "yuv420p",
            "-t", str(duration),
            temp_video
        ]

        logger.info(f"[VIDEO] 执行: {' '.join(cmd_images)}")
        proc = await asyncio.create_subprocess_exec(
            *cmd_images,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()

        if proc.returncode != 0:
            logger.error(f"[VIDEO] FFmpeg 图像合成失败: {stderr.decode()}")
            raise RuntimeError(f"FFmpeg failed: {stderr.decode()}")

        # 2. 合并音频（混音）
        if audio_paths:
            # 合并多个音频
            temp_audio_list = os.path.join(self.output_dir, "temp_audio.txt")
            with open(temp_audio_list, "w") as f:
                for audio in audio_paths:
                    f.write(f"file '{audio}'\n")

            temp_audio = os.path.join(self.output_dir, "temp_audio.mp3")
            cmd_audio = [
                "ffmpeg", "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", temp_audio_list,
                "-c", "copy",
                temp_audio
            ]
            proc = await asyncio.create_subprocess_exec(
                *cmd_audio,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()

            # 3. 视频 + 音频合并
            cmd_final = ["ffmpeg", "-y", "-i", temp_video, "-i", temp_audio]

            if subtitle_path and os.path.exists(subtitle_path):
                cmd_final += ["-vf", f"subtitles={subtitle_path}:force_style='FontName={self.config.get('font', 'SimHei')}'"]

            cmd_final += [
                "-c:v", "copy",
                "-c:a", "aac",
                "-shortest",
                output_path
            ]

            logger.info(f"[VIDEO] 合并音视频...")
            proc = await asyncio.create_subprocess_exec(
                *cmd_final,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await proc.communicate()

            if proc.returncode != 0:
                logger.error(f"[VIDEO] 音视频合并失败: {stderr.decode()}")
                # 降级：只有视频
                import shutil
                shutil.copy(temp_video, output_path)
        else:
            import shutil
            shutil.copy(temp_video, output_path)

        # 清理临时文件
        for f in [images_list, temp_video]:
            if os.path.exists(f):
                os.remove(f)

    async def _create_placeholder_video(self, output_path: str, duration: float):
        """创建占位视频（测试用）"""
        logger.warning("[VIDEO] 创建占位视频（需配置 FFmpeg）")

        # 使用 FFmpeg 生成纯色测试视频
        width, height = self.resolution.split("x")
        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", f"color=c=purple:s={self.resolution}:d={duration}",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            output_path
        ]

        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await proc.communicate()
        except FileNotFoundError:
            logger.error("[VIDEO] FFmpeg 未安装！请先安装 FFmpeg")

    def get_video_info(self, video_path: str) -> dict:
        """获取视频信息"""
        if not os.path.exists(video_path):
            return {}

        cmd = [
            "ffprobe", "-v", "quiet",
            "-print_format", "json",
            "-show_format", "-show_streams",
            video_path
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True)
            import json
            info = json.loads(result.stdout)
            return {
                "duration": float(info.get("format", {}).get("duration", 0)),
                "size": int(info.get("format", {}).get("size", 0)),
                "format": info.get("format", {}).get("format_name", "unknown")
            }
        except Exception as e:
            logger.error(f"[VIDEO] 获取视频信息失败: {e}")
            return {}
