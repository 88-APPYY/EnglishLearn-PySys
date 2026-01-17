@echo off
chcp 65001 >nul
title 英语词汇学习系统

echo ========================================
echo    英语词汇学习系统 - 启动中...
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.6+
    echo.
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit
)

echo [信息] Python 已安装
echo [信息] 正在启动应用...
echo.

python vocabulary_app.py

if errorlevel 1 (
    echo.
    echo [错误] 应用启动失败
    pause
)
