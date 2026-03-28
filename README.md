# 🌙 造梦空间 Dream Space

> 输入你的梦境，AI 将其化为真实视频

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)
![React](https://img.shields.io/badge/React-18-61dafb.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 功能特性

- 🎬 **一键生成** — 输入梦境文字，自动生成完整视频
- 🧠 **AI 解析** — LLM 智能解析场景、情绪、人物
- 🎨 **文生图** — DALL-E / Stable Diffusion 生成梦境画面
- 🎙️ **TTS 配音** — Edge TTS / OpenAI TTS 多音色选择
- 📝 **自动字幕** — SRT/ASS 格式字幕
- 🎥 **FFmpeg 合成** — 专业级视频输出
- 📱 **竖屏输出** — 适配抖音/快手/小红书

## 项目架构

```
DreamSpace/
├── backend/
│   ├── main.py              # FastAPI 主入口
│   ├── config.toml          # 配置文件
│   ├── requirements.txt     # Python 依赖
│   └── services/
│       ├── llm_service.py       # LLM 解析服务
│       ├── tts_service.py       # 语音合成服务
│       ├── image_service.py     # 文生图服务
│       ├── subtitle_service.py   # 字幕服务
│       ├── video_service.py     # 视频合成服务
│       └── workflow.py          # 工作流编排
├── frontend/
│   ├── src/
│   │   ├── App.jsx           # React 主组件
│   │   └── main.jsx          # 入口文件
│   ├── index.html
│   └── package.json
└── README.md
```

## 快速开始

### 1. 后端安装

```bash
cd backend

# 创建虚拟环境
python -m venv venv
.\venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置 API Key
# 编辑 config.toml，填入你的 API Key
```

### 2. 启动后端

```bash
python main.py
# API 地址: http://localhost:8080
# 文档地址: http://localhost:8080/docs
```

### 3. 前端安装

```bash
cd frontend

npm install
npm run dev
# 前端地址: http://localhost:5173
```

### 4. 打开浏览器

访问 `http://localhost:5173`，输入你的梦境，开始造梦！

## 配置说明

编辑 `backend/config.toml`：

```toml
# LLM 配置
[llm]
provider = "openai"           # openai / moonshot / deepseek
api_key = "your-api-key"       # 填入你的 API Key
model = "gpt-4o-mini"

# TTS 配置
[tts]
provider = "edge"              # edge / openai
voice = "zh-CN-XiaoxiaoNeural"

# 文生图配置
[image]
provider = "openai"            # openai / stable-diffusion / kling
model = "dalle-3"
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/dream/generate` | 创建梦境视频任务 |
| GET | `/api/task/{task_id}` | 查询任务状态 |
| GET | `/api/video/{task_id}` | 下载生成的视频 |
| GET | `/api/config` | 获取可用配置选项 |

## 技术栈

**后端**
- FastAPI — 高性能 Python Web 框架
- Edge TTS — 微软 Azure 语音合成
- OpenAI SDK — GPT-4 / DALL-E 3
- FFmpeg — 视频处理

**前端**
- React 18
- Framer Motion — 动画
- Tailwind CSS — 样式
- Zustand — 状态管理

## 开发说明

项目基于 [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) 的架构设计，针对梦境场景进行了定制化开发。

## License

MIT License
