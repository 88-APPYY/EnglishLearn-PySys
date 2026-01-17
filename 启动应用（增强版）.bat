@echo off
chcp 65001 >nul
title 英语词汇学习系统（增强版）

echo ========================================
echo    英语词汇学习系统 - 增强版
echo    ✨ 单词编辑 📊 数据图表 🔊 语音朗读
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python
    pause
    exit
)

echo [信息] 检查依赖库...
echo.

python -c "import matplotlib" >nul 2>&1
if errorlevel 1 (
    echo [警告] 未安装 matplotlib（图表功能不可用）
    echo [提示] 安装命令: pip install matplotlib
    echo.
) else (
    echo [信息] matplotlib 已安装 ✓
)

python -c "import pyttsx3" >nul 2>&1
if errorlevel 1 (
    echo [警告] 未安装 pyttsx3（语音功能不可用）
    echo [提示] 安装命令: pip install pyttsx3
    echo.
) else (
    echo [信息] pyttsx3 已安装 ✓
)

echo [信息] 正在启动应用...
echo.

python vocabulary_app_enhanced.py

if errorlevel 1 (
    echo.
    echo [错误] 应用启动失败
    pause
)
