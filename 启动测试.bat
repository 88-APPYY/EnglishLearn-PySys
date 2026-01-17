@echo off
chcp 65001 >nul
title 测试高清版

echo 正在测试高清版...
echo.

python test_hd.py

echo.
echo 如果看到测试窗口，说明基本功能正常
echo 按任意键继续测试完整版...
pause

python vocabulary_app_hd.py

pause
