@echo off
chcp 65001 >nul
title 英语词汇学习系统（高清版）

echo ========================================
echo    英语词汇学习系统 - 高清版
echo    高DPI 支持 ECharts 图表 优美界面
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python
    echo.
    echo 请先安装 Python 3.6+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit
)

echo [信息] 检查依赖库...
echo.

python -c "import pyecharts" >nul 2>&1
if errorlevel 1 (
    echo [提示] 未安装 pyecharts（ECharts 图表不可用）
    echo         安装命令: pip install pyecharts
    echo         将使用 matplotlib 备用方案
    echo.
) else (
    echo [信息] pyecharts 已安装 (ECharts 图表可用)
)

python -c "import matplotlib" >nul 2>&1
if errorlevel 1 (
    echo [提示] 未安装 matplotlib（备用图表不可用）
    echo         安装命令: pip install matplotlib
    echo.
) else (
    echo [信息] matplotlib 已安装
)

python -c "import pyttsx3" >nul 2>&1
if errorlevel 1 (
    echo [提示] 未安装 pyttsx3（语音功能不可用）
    echo         安装命令: pip install pyttsx3
    echo.
) else (
    echo [信息] pyttsx3 已安装
)

echo [信息] 正在启动高清版应用...
echo.
echo 提示：如果启动失败，请使用增强版：
echo       双击 "启动应用（增强版）.bat"
echo.

python vocabulary_app_hd.py

if errorlevel 1 (
    echo.
    echo [错误] 应用启动失败
    echo.
    echo 建议：使用增强版（功能相同，更稳定）
    echo       双击 "启动应用（增强版）.bat"
    pause
)

