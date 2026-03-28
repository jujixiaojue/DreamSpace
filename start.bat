@echo off
chcp 65001 >nul
title 造梦空间 - Dream Space

echo.
echo  ╔═══════════════════════════════════════════╗
echo  ║     🌙 造梦空间 Dream Space 启动中...      ║
echo  ╚═══════════════════════════════════════════╝
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Python，请先安装 Python 3.11+
    pause
    exit /b 1
)

REM 检查 Node
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到 Node.js，请先安装 Node.js
    pause
    exit /b 1
)

echo [1/3] 检查依赖...
cd /d %~dp0

REM 安装后端依赖
if not exist "backend\venv" (
    echo 创建后端虚拟环境...
    python -m venv backend\venv
)

echo [2/3] 激活虚拟环境并安装 Python 包...
call backend\venv\Scripts\activate.bat
pip install -q -r backend\requirements.txt

echo [3/3] 启动服务...
echo.

REM 后台启动后端
start "DreamSpace-Backend" cmd /k "cd /d %~dp0\backend && python main.py"

REM 等待后端启动
timeout /t 3 /nobreak >nul

REM 启动前端
start "DreamSpace-Frontend" cmd /k "cd /d %~dp0\frontend && npm run dev"

echo.
echo ✅ 服务已启动！
echo    后端 API: http://localhost:8080
echo    前端界面: http://localhost:5173
echo.
echo 按任意键打开浏览器...
pause >nul
start http://localhost:5173
