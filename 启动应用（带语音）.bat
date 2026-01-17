@echo off
chcp 65001 >nul
title 英语词汇学习系统（带语音）

echo ========================================
echo    英语词汇学习系统 - 启动中...
echo    (带语音朗读功能 🔊)
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python
    pause
    exit
)

echo [信息] 检查语音库...
python -c "import pyttsx3" >nul 2>&1
if errorlevel 1 (
    echo [警告] 未安装 pyttsx3 语音库
    echo [提示] 应用仍可正常使用，但没有语音功能
    echo.
    echo 如需语音功能，请运行: pip install pyttsx3
    echo.
    timeout /t 3 >nul
) else (
    echo [信息] 语音库已安装 ✓
)

echo [信息] 正在启动应用...
echo.

python vocabulary_app_with_tts.py

if errorlevel 1 (
    echo.
    echo [错误] 应用启动失败
    pause
)
