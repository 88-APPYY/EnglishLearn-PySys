@echo off
chcp 65001 >nul
echo ========================================
echo 测试高清版图表功能
echo ========================================
echo.
python test_hd_charts.py
echo.
echo ========================================
echo 测试完成！
echo 如果看到 ✅ 表示图表功能正常
echo 生成的测试图表文件：
echo   - test_pie.html (饼图)
echo   - test_bar.html (柱状图)
echo   - test_line.html (折线图)
echo ========================================
pause
