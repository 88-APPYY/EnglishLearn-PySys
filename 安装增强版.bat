@echo off
chcp 65001 >nul
title 安装增强版依赖

echo ========================================
echo    安装增强版依赖
echo ========================================
echo.
echo 增强版功能：
echo   ✏️  单词编辑
echo   📊 数据图表
echo   🔍 实时搜索
echo   🔊 语音朗读
echo.
echo 需要安装的库：
echo   - matplotlib (图表功能)
echo   - pyttsx3 (语音功能)
echo.
echo ========================================
echo.

pause

echo [1/2] 正在安装 matplotlib...
pip install matplotlib -i https://pypi.tuna.tsinghua.edu.cn/simple

if errorlevel 1 (
    echo [错误] matplotlib 安装失败
    pause
    exit
)

echo.
echo [2/2] 正在安装 pyttsx3...
pip install pyttsx3 -i https://pypi.tuna.tsinghua.edu.cn/simple

if errorlevel 1 (
    echo [错误] pyttsx3 安装失败
    pause
    exit
)

echo.
echo ========================================
echo   ✅ 安装完成！
echo ========================================
echo.
echo 现在可以运行增强版了：
echo   双击 "启动应用（增强版）.bat"
echo.
echo 或者命令行运行：
echo   python vocabulary_app_enhanced.py
echo.

pause
