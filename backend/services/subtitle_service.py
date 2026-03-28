"""
字幕服务 - 生成 SRT/ASS 字幕
Dream Space - Subtitle Service
"""

import os
from typing import List, Dict
from loguru import logger

class SubtitleService:
    """字幕生成服务"""

    def __init__(self, config: dict):
        self.config = config["subtitle"]
        self.font = self.config.get("font", "SimHei")
        self.font_size = self.config.get("font_size", 48)
        self.color = self.config.get("color", "#FFFFFF")
        self.background_color = self.config.get("background_color", "#00000080")
        self.position = self.config.get("position", "bottom")
        self.output_dir = config["paths"]["subtitles"]

    def create_srt(self, narrations: List[Dict], task_id: str) -> str:
        """
        根据旁白列表生成 SRT 字幕文件
        narrations: [{"text": "旁白文字", "start": 0.0, "end": 5.0}, ...]
        """
        os.makedirs(self.output_dir, exist_ok=True)
        output_path = os.path.join(self.output_dir, f"{task_id}.srt")

        logger.info(f"[SUB] 生成 SRT 字幕: {output_path}")

        lines = []
        for i, nar in enumerate(narrations, 1):
            start = self._format_time(nar["start"])
            end = self._format_time(nar["end"])
            lines.append(f"{i}")
            lines.append(f"{start} --> {end}")
            lines.append(nar["text"])
            lines.append("")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        logger.info(f"[SUB] SRT 字幕生成成功: {output_path}")
        return output_path

    def create_ass(self, narrations: List[Dict], task_id: str) -> str:
        """
        生成 ASS 高级字幕（支持样式）
        """
        os.makedirs(self.output_dir, exist_ok=True)
        output_path = os.path.join(self.output_dir, f"{task_id}.ass")

        logger.info(f"[SUB] 生成 ASS 字幕: {output_path}")

        # ASS Header
        header = """[Script Info]
Title: 造梦空间字幕
ScriptType: v4.00+
Collisions: Normal
PlayDepth: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},{size},&H00{color_hex},&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,2,{alignment},10,10,30,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""".format(
            font=self.font,
            size=self.font_size,
            color_hex=self.color.replace("#", ""),
            alignment=2 if self.position == "bottom" else 8  # 底部=2，顶部=8
        )

        lines = []
        for nar in narrations:
            start = self._format_ass_time(nar["start"])
            end = self._format_ass_time(nar["end"])
            text = nar["text"].replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
            lines.append(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(header + "\n".join(lines))

        logger.info(f"[SUB] ASS 字幕生成成功: {output_path}")
        return output_path

    def _format_time(self, seconds: float) -> str:
        """格式化为 SRT 时间格式 HH:MM:SS,mmm"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    def _format_ass_time(self, seconds: float) -> str:
        """格式化为 ASS 时间格式 HH:MM:SS.cc"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        centis = int((seconds - int(seconds)) * 100)
        return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"

    def create_word_timing(self, text: str, duration: float) -> List[Dict]:
        """
        将长文本切分为单词级别时间轴（用于卡拉OK效果）
        返回: [{"word": "词语", "start": 0.0, "end": 0.5}, ...]
        """
        # 简单实现：平均分配
        import re
        words = re.findall(r'[\u4e00-\u9fa5]+|[a-zA-Z]+', text)
        if not words:
            return []

        word_duration = duration / len(words)
        timings = []
        current_time = 0.0

        for word in words:
            timings.append({
                "word": word,
                "start": round(current_time, 2),
                "end": round(current_time + word_duration, 2)
            })
            current_time += word_duration

        return timings
