"""
造梦空间 - FastAPI 主入口
Dream Space - Main API Entry
"""

import sys
import os

# 添加 backend 目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Optional, List
import uuid
import json
from datetime import datetime
from loguru import logger

# 导入服务
from services.llm_service import LLMService
from services.tts_service import TTSService
from services.image_service import ImageService
from services.video_service import VideoService
from services.subtitle_service import SubtitleService
from services.workflow import DreamWorkflow

# ==================== 配置 ====================
import toml
config = toml.load("config.toml")

# ==================== 日志配置 ====================
logger.add(
    os.path.join(config["paths"]["logs"], f"dream_{datetime.now().strftime('%Y%m%d')}.log"),
    rotation="00:00",
    retention="7 days",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)

# ==================== FastAPI ====================
app = FastAPI(
    title="造梦空间 API",
    description="输入梦境文字，生成梦幻视频",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化服务
llm_service = LLMService(config)
tts_service = TTSService(config)
image_service = ImageService(config)
subtitle_service = SubtitleService(config)
video_service = VideoService(config)
workflow = DreamWorkflow(llm_service, tts_service, image_service, subtitle_service, video_service, config)

# ==================== 数据模型 ====================
class DreamInput(BaseModel):
    """梦境输入"""
    text: str = Field(..., description="梦境描述文字", min_length=5, max_length=2000)
    style: Optional[str] = Field(None, description="梦境风格：dreamy/nightmare/surreal/romantic/mysterious")
    duration: Optional[int] = Field(60, description="视频时长（秒）", ge=15, le=300)
    voice: Optional[str] = Field(None, description="配音音色")
    user_id: Optional[str] = Field(None, description="用户ID")

class TaskStatus(BaseModel):
    """任务状态"""
    task_id: str
    status: str  # pending / processing / completed / failed
    progress: float  # 0.0 ~ 1.0
    message: str
    video_url: Optional[str] = None
    created_at: str
    updated_at: str

# 任务存储（内存，正式环境换数据库）
tasks = {}

# ==================== API 路由 ====================

@app.get("/")
async def root():
    """健康检查"""
    return {"status": "ok", "service": "造梦空间", "version": "1.0.0"}

@app.post("/api/dream/generate", response_model=TaskStatus)
async def generate_dream_video(dream: DreamInput):
    """
    🎬 生成梦境视频
    
    输入梦境描述，返回任务ID，后续通过 /api/task/{task_id} 查询进度
    """
    task_id = str(uuid.uuid4())
    
    tasks[task_id] = {
        "task_id": task_id,
        "status": "pending",
        "progress": 0.0,
        "message": "任务已创建，等待处理...",
        "video_url": None,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    
    logger.info(f"[{task_id}] 新梦境任务: {dream.text[:50]}...")
    
    # 后台运行（实际项目中用 Celery / APScheduler）
    import asyncio
    asyncio.create_task(workflow.run(task_id, dream, tasks))
    
    return tasks[task_id]

@app.get("/api/task/{task_id}", response_model=TaskStatus)
async def get_task_status(task_id: str):
    """📊 查询任务状态"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    return tasks[task_id]

@app.get("/api/tasks")
async def list_tasks(limit: int = 10):
    """📋 最近任务列表"""
    task_list = sorted(tasks.values(), key=lambda x: x["updated_at"], reverse=True)
    return {"total": len(tasks), "tasks": task_list[:limit]}

@app.get("/api/video/{task_id}")
async def get_video(task_id: str):
    """🎥 获取生成的视频文件"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    task = tasks[task_id]
    if task["status"] != "completed":
        raise HTTPException(status_code=400, detail="视频尚未生成完成")
    
    video_path = os.path.join(config["paths"]["output"], f"{task_id}.mp4")
    if not os.path.exists(video_path):
        raise HTTPException(status_code=404, detail="视频文件不存在")
    
    return FileResponse(video_path, media_type="video/mp4", filename=f"dream_{task_id}.mp4")

@app.get("/api/config")
async def get_config():
    """⚙️ 获取可用配置选项"""
    return {
        "styles": ["dreamy", "nightmare", "surreal", "romantic", "mysterious"],
        "voices": [
            {"id": "zh-CN-XiaoxiaoNeural", "name": "晓晓（女声）"},
            {"id": "zh-CN-YunxiNeural", "name": "云希（男声）"},
            {"id": "zh-CN-XiaoyiNeural", "name": "小艺（女声）"},
            {"id": "en-US-JennyNeural", "name": "Jenny（英文女声）"},
        ],
        "durations": [15, 30, 60, 90, 120, 180, 300],
        "video_sizes": ["1080x1920", "1920x1080", "1080x1080"]
    }

# ==================== 主程序 ====================
if __name__ == "__main__":
    import uvicorn
    port = config.get("PORT", 8080)
    host = config.get("HOST", "0.0.0.0")
    logger.info(f"🚀 造梦空间 API 启动中... http://{host}:{port}")
    uvicorn.run(app, host=host, port=port, reload=False)
