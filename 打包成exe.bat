@echo off
chcp 65001 >nul
title 打包英语词汇学习系统

echo ========================================
echo    打包英语词汇学习系统为 EXE
echo ========================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python
    pause
    exit
)

echo [1/3] 检查 PyInstaller...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo [信息] PyInstaller 未安装，正在安装...
    pip install pyinstaller
) else (
    echo [信息] PyInstaller 已安装
)

echo.
echo [2/3] 开始打包...
echo.

pyinstaller --onefile --windowed --name "英语词汇学习系统" --icon=NONE vocabulary_app.py

if errorlevel 1 (
    echo.
    echo [错误] 打包失败
    pause
    exit
)

echo.
echo [3/3] 打包完成！
echo.
echo ========================================
echo  可执行文件位置: dist\英语词汇学习系统.exe
echo ========================================
echo.
echo 提示：首次运行可能需要几秒钟启动时间
echo.

pause
