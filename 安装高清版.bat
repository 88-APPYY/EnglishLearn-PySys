@echo off
chcp 65001 >nul
title 安装高清版依赖

echo ========================================
echo    安装高清版依赖
echo ========================================
echo.
echo 高清版功能：
echo   ✨ 高 DPI 支持（自适应屏幕分辨率）
echo   📊 ECharts 交互式图表
echo   🎨 优美的界面设计
echo   🔊 语音朗读
echo.
echo 需要安装的库：
echo   - pyecharts (ECharts 图表，推荐)
echo   - matplotlib (备用图表)
echo   - pyttsx3 (语音功能)
echo.
echo ========================================
echo.

pause

echo [1/3] 正在安装 pyecharts...
pip install pyecharts -i https://pypi.tuna.tsinghua.edu.cn/simple

if errorlevel 1 (
    echo [错误] pyecharts 安装失败
    pause
    exit
)

echo.
echo [2/3] 正在安装 matplotlib...
pip install matplotlib -i https://pypi.tuna.tsinghua.edu.cn/simple

if errorlevel 1 (
    echo [警告] matplotlib 安装失败（可选）
)

echo.
echo [3/3] 正在安装 pyttsx3...
pip install pyttsx3 -i https://pypi.tuna.tsinghua.edu.cn/simple

if errorlevel 1 (
    echo [警告] pyttsx3 安装失败（可选）
)

echo.
echo ========================================
echo   ✅ 安装完成！
echo ========================================
echo.
echo 现在可以运行高清版了：
echo   双击 "启动应用（高清版）.bat"
echo.
echo 或者命令行运行：
echo   python vocabulary_app_hd.py
echo.

pause
