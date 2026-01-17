@echo off
chcp 65001 >nul
title 添加示例数据

echo ========================================
echo    添加示例单词数据
echo ========================================
echo.
echo 此工具将为您的账号添加 15 个示例单词
echo 方便快速测试应用功能
echo.

python 添加示例数据.py

pause
