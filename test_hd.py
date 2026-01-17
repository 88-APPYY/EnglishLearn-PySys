#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试高清版启动"""

import tkinter as tk
from tkinter import ttk, messagebox

def test_window():
    root = tk.Tk()
    root.title("测试窗口")
    
    # 高 DPI 支持
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
        print("✓ DPI 感知已启用")
    except Exception as e:
        print(f"✗ DPI 感知失败: {e}")
    
    # 更新窗口
    root.update_idletasks()
    
    # 获取屏幕尺寸
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    print(f"✓ 屏幕尺寸: {screen_width}x{screen_height}")
    
    # 设置窗口大小
    window_width = min(int(screen_width * 0.75), 1400)
    window_height = min(int(screen_height * 0.75), 900)
    print(f"✓ 窗口尺寸: {window_width}x{window_height}")
    
    # 居中
    x = (screen_width - window_width) // 2
    y = (screen_height - window_height) // 2
    
    root.geometry(f"{window_width}x{window_height}+{x}+{y}")
    
    # 测试样式
    try:
        style = ttk.Style()
        style.theme_use('clam')
        print("✓ 主题设置成功")
    except Exception as e:
        print(f"✗ 主题设置失败: {e}")
    
    # 添加测试内容
    frame = ttk.Frame(root, padding="50")
    frame.pack(expand=True)
    
    ttk.Label(frame, text="高清版测试", font=('Arial', 24, 'bold')).pack(pady=20)
    ttk.Label(frame, text=f"窗口尺寸: {window_width}x{window_height}").pack(pady=10)
    ttk.Label(frame, text=f"屏幕尺寸: {screen_width}x{screen_height}").pack(pady=10)
    
    ttk.Button(frame, text="测试成功！点击关闭", 
              command=root.destroy).pack(pady=20)
    
    print("✓ 窗口创建成功")
    print("\n如果看到窗口，说明基本功能正常！")
    
    root.mainloop()

if __name__ == "__main__":
    print("="*50)
    print("  高清版启动测试")
    print("="*50)
    print()
    
    try:
        test_window()
        print("\n✓ 测试完成")
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
