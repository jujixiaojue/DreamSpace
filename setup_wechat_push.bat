@echo off
REM AI 灵感广场 - Windows 定时任务设置脚本
REM 每天早上 9 点、中午 12 点、晚上 18 点推送到微信

setlocal enabledelayedexpansion

echo.
echo ========================================
echo AI 灵感广场 - 定时推送任务设置
echo ========================================
echo.

REM 设置 Python 路径
set PYTHON_PATH=C:\Users\李柔柔\AppData\Local\Programs\Python\Python312\python.exe
set SCRIPT_PATH=F:\git\DreamSpace\openclaw_pusher.py

REM 检查 Python 是否存在
if not exist "%PYTHON_PATH%" (
    echo [ERROR] Python 未找到: %PYTHON_PATH%
    pause
    exit /b 1
)

echo [OK] Python 路径: %PYTHON_PATH%
echo [OK] 脚本路径: %SCRIPT_PATH%
echo.

REM 创建定时任务 - 早上 9 点
echo [*] 创建定时任务: 每天 09:00
schtasks /create /tn "AI灵感广场-早间推送" /tr "%PYTHON_PATH% %SCRIPT_PATH%" /sc daily /st 09:00 /f
if %errorlevel% equ 0 (
    echo [OK] 早间推送任务已创建
) else (
    echo [!] 早间推送任务创建失败
)

REM 创建定时任务 - 中午 12 点
echo [*] 创建定时任务: 每天 12:00
schtasks /create /tn "AI灵感广场-中午推送" /tr "%PYTHON_PATH% %SCRIPT_PATH%" /sc daily /st 12:00 /f
if %errorlevel% equ 0 (
    echo [OK] 中午推送任务已创建
) else (
    echo [!] 中午推送任务创建失败
)

REM 创建定时任务 - 晚上 18 点
echo [*] 创建定时任务: 每天 18:00
schtasks /create /tn "AI灵感广场-晚间推送" /tr "%PYTHON_PATH% %SCRIPT_PATH%" /sc daily /st 18:00 /f
if %errorlevel% equ 0 (
    echo [OK] 晚间推送任务已创建
) else (
    echo [!] 晚间推送任务创建失败
)

echo.
echo ========================================
echo 定时任务设置完成！
echo ========================================
echo.
echo 已创建的任务:
echo   • AI灵感广场-早间推送   (每天 09:00)
echo   • AI灵感广场-中午推送   (每天 12:00)
echo   • AI灵感广场-晚间推送   (每天 18:00)
echo.
echo 查看任务: schtasks /query /tn "AI灵感广场*"
echo 删除任务: schtasks /delete /tn "AI灵感广场-早间推送" /f
echo.
pause
