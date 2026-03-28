"""
梦境工作流 - 串联所有服务
Dream Space - Main Workflow Orchestrator
"""

import asyncio
import os
from datetime import datetime
from typing import Dict
from loguru import logger

class DreamWorkflow:
    """梦境视频生成工作流"""

    def __init__(self, llm, tts, image, subtitle, video, config):
        self.llm = llm
        self.tts = tts
        self.image = image
        self.subtitle = subtitle
        self.video = video
        self.config = config

    async def run(self, task_id: str, dream_input, tasks: dict):
        """
        执行完整的梦境视频生成流程
        """
        task = tasks[task_id]
        start_time = datetime.now()

        logger.info(f"[WORKFLOW] 🎬 梦境任务 {task_id} 开始执行")
        logger.info(f"[WORKFLOW] 输入: {dream_input.text[:80]}...")

        try:
            # ========== 步骤 1: 解析梦境 ==========
            task["status"] = "processing"
            task["progress"] = 0.05
            task["message"] = "🔮 正在解析梦境..."
            await asyncio.sleep(0.5)

            dream_analysis = self.llm.parse_dream(dream_input.text, dream_input.style or "dreamy")
            scenes = dream_analysis["scenes"]
            logger.info(f"[WORKFLOW] 解析完成: {len(scenes)} 个场景, 情绪: {dream_analysis['mood']}")

            # ========== 步骤 2: 生成场景图像 ==========
            task["progress"] = 0.15
            task["message"] = "🎨 正在生成梦境图像..."
            await asyncio.sleep(0.5)

            image_paths = []
            for i, scene in enumerate(scenes):
                try:
                    img_path = await self.image.generate_image(
                        description=scene["description"],
                        task_id=task_id,
                        scene_index=i,
                        style=dream_input.style or "dreamy"
                    )
                    image_paths.append(img_path)
                except Exception as e:
                    logger.error(f"[WORKFLOW] 图像生成失败 (场景{i+1}): {e}")
                    image_paths.append(None)

                task["progress"] = 0.15 + (0.25 * (i + 1) / len(scenes))
                task["message"] = f"🎨 生成图像中... ({i+1}/{len(scenes)})"

            # ========== 步骤 3: 生成配音 ==========
            task["progress"] = 0.40
            task["message"] = "🎙️ 正在生成配音..."
            await asyncio.sleep(0.5)

            audio_paths = []
            narrations = []
            current_time = 0.0

            for i, scene in enumerate(scenes):
                try:
                    # 生成旁白文字
                    narration_text = self.llm.generate_narration(
                        dream_input.text,
                        scene["description"]
                    )
                    # TTS 转换
                    audio_path = await self.tts.generate_speech(
                        text=narration_text,
                        task_id=task_id,
                        scene_index=i,
                        voice=dream_input.voice
                    )
                    audio_paths.append(audio_path)

                    # 记录字幕时间轴
                    duration = scene.get("duration", 5.0)
                    narrations.append({
                        "text": narration_text,
                        "start": current_time,
                        "end": current_time + duration
                    })
                    current_time += duration

                except Exception as e:
                    logger.error(f"[WORKFLOW] 配音生成失败 (场景{i+1}): {e}")
                    audio_paths.append(None)

                task["progress"] = 0.40 + (0.25 * (i + 1) / len(scenes))
                task["message"] = f"🎙️ 生成配音中... ({i+1}/{len(scenes)})"

            # ========== 步骤 4: 生成字幕 ==========
            task["progress"] = 0.65
            task["message"] = "📝 正在生成字幕..."
            await asyncio.sleep(0.5)

            subtitle_path = None
            if narrations:
                try:
                    # 生成 SRT 字幕
                    subtitle_path = self.subtitle.create_srt(narrations, task_id)
                    # 同时生成 ASS 高级字幕
                    self.subtitle.create_ass(narrations, task_id)
                    logger.info(f"[WORKFLOW] 字幕生成完成: {subtitle_path}")
                except Exception as e:
                    logger.error(f"[WORKFLOW] 字幕生成失败: {e}")

            # ========== 步骤 5: 合成视频 ==========
            task["progress"] = 0.70
            task["message"] = "🎥 正在合成视频..."
            await asyncio.sleep(0.5)

            # 过滤有效的图像路径
            valid_images = [p for p in image_paths if p and os.path.exists(p)]

            if not valid_images:
                raise ValueError("没有有效的图像文件")

            total_duration = current_time

            video_path = await self.video.generate_video(
                task_id=task_id,
                image_paths=valid_images,
                audio_paths=[p for p in audio_paths if p and os.path.exists(p)],
                subtitle_path=subtitle_path,
                total_duration=total_duration
            )

            # ========== 完成 ==========
            elapsed = (datetime.now() - start_time).total_seconds()
            task["status"] = "completed"
            task["progress"] = 1.0
            task["message"] = f"✅ 完成！耗时 {elapsed:.1f} 秒"
            task["video_url"] = f"/api/video/{task_id}"
            task["updated_at"] = datetime.now().isoformat()

            logger.info(f"[WORKFLOW] ✅ 任务 {task_id} 完成！耗时 {elapsed:.1f} 秒")

        except Exception as e:
            logger.error(f"[WORKFLOW] ❌ 任务 {task_id} 失败: {e}")
            task["status"] = "failed"
            task["message"] = f"❌ 生成失败: {str(e)}"
            task["updated_at"] = datetime.now().isoformat()

    async def get_estimated_time(self, dream_text: str) -> int:
        """估算生成所需时间（秒）"""
        # 粗略估算：每50字约需30秒
        return max(30, len(dream_text) * 0.6)
