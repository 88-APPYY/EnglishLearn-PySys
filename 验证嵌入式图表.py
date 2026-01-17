# -*- coding: utf-8 -*-
"""验证嵌入式图表功能是否正常"""
import sys
import os

def check_dependencies():
    """检查依赖"""
    print("=" * 60)
    print("检查依赖库...")
    print("=" * 60)
    
    results = []
    
    # 检查 matplotlib
    try:
        import matplotlib
        print(f"✅ matplotlib {matplotlib.__version__}")
        results.append(True)
    except ImportError:
        print("❌ matplotlib 未安装")
        print("   安装方法: pip install matplotlib")
        results.append(False)
    
    # 检查 tkinter
    try:
        import tkinter
        print(f"✅ tkinter (Python 内置)")
        results.append(True)
    except ImportError:
        print("❌ tkinter 未安装")
        results.append(False)
    
    # 检查 sqlite3
    try:
        import sqlite3
        print(f"✅ sqlite3 (Python 内置)")
        results.append(True)
    except ImportError:
        print("❌ sqlite3 未安装")
        results.append(False)
    
    return all(results)

def check_database():
    """检查数据库"""
    print("\n" + "=" * 60)
    print("检查数据库...")
    print("=" * 60)
    
    if not os.path.exists('vocabulary.db'):
        print("❌ 数据库文件不存在")
        print("   请先运行应用创建数据库")
        return False
    
    import sqlite3
    conn = sqlite3.connect('vocabulary.db')
    cursor = conn.cursor()
    
    # 检查表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    required_tables = ['users', 'words', 'user_word_progress']
    for table in required_tables:
        if table in tables:
            print(f"✅ 表 {table} 存在")
        else:
            print(f"❌ 表 {table} 不存在")
            conn.close()
            return False
    
    # 检查数据
    cursor.execute("SELECT COUNT(*) FROM words")
    word_count = cursor.fetchone()[0]
    print(f"✅ 单词数据: {word_count} 条")
    
    cursor.execute("SELECT COUNT(*) FROM user_word_progress")
    progress_count = cursor.fetchone()[0]
    print(f"✅ 学习进度: {progress_count} 条")
    
    conn.close()
    
    if word_count == 0:
        print("⚠️  数据库中没有单词，建议运行 '添加示例数据.bat'")
    
    return True

def check_application():
    """检查应用文件"""
    print("\n" + "=" * 60)
    print("检查应用文件...")
    print("=" * 60)
    
    if not os.path.exists('vocabulary_app_hd.py'):
        print("❌ vocabulary_app_hd.py 不存在")
        return False
    
    print("✅ vocabulary_app_hd.py 存在")
    
    # 检查是否包含嵌入式图表方法
    with open('vocabulary_app_hd.py', 'r', encoding='utf-8') as f:
        content = f.read()
        
        if 'show_embedded_chart' in content:
            print("✅ 包含 show_embedded_chart 方法")
        else:
            print("❌ 缺少 show_embedded_chart 方法")
            return False
        
        if 'create_pie_chart_embedded' in content:
            print("✅ 包含 create_pie_chart_embedded 方法")
        else:
            print("❌ 缺少 create_pie_chart_embedded 方法")
            return False
        
        if 'FigureCanvasTkAgg' in content:
            print("✅ 包含 FigureCanvasTkAgg 集成")
        else:
            print("❌ 缺少 FigureCanvasTkAgg 集成")
            return False
    
    return True

def run_chart_test():
    """运行图表测试"""
    print("\n" + "=" * 60)
    print("运行图表测试...")
    print("=" * 60)
    
    try:
        import tkinter as tk
        from tkinter import ttk
        import sqlite3
        from matplotlib.figure import Figure
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import matplotlib.pyplot as plt
        
        # 配置中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
        plt.rcParams['axes.unicode_minus'] = False
        
        # 创建测试窗口
        root = tk.Tk()
        root.title("图表测试")
        root.geometry("800x600")
        
        # 获取数据
        conn = sqlite3.connect('vocabulary.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users LIMIT 1")
        user_result = cursor.fetchone()
        
        if not user_result:
            print("❌ 没有用户数据")
            conn.close()
            root.destroy()
            return False
        
        user_id = user_result[0]
        
        cursor.execute("""
            SELECT mastery_level, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY mastery_level
        """, (user_id,))
        mastery_data = cursor.fetchall()
        conn.close()
        
        if not mastery_data:
            print("❌ 没有学习进度数据")
            root.destroy()
            return False
        
        # 创建图表
        fig = Figure(figsize=(8, 5), dpi=100, facecolor='white')
        ax = fig.add_subplot(111)
        
        mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
        labels = [mastery_names.get(level, '未知') for level, _ in mastery_data]
        sizes = [count for _, count in mastery_data]
        colors = ['#ff9999', '#66b3ff', '#99ff99']
        
        ax.pie(sizes, labels=labels, colors=colors[:len(sizes)], 
               autopct='%1.1f%%', startangle=90)
        ax.set_title('测试图表 - 掌握度分布', fontsize=14, fontweight='bold')
        
        # 嵌入到 Tkinter
        canvas = FigureCanvasTkAgg(fig, master=root)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=20)
        
        ttk.Label(root, text="✅ 图表测试成功！关闭窗口继续...", 
                 font=('Microsoft YaHei UI', 12)).pack(pady=10)
        
        print("✅ 图表测试窗口已打开")
        print("   请查看窗口中的图表是否正常显示")
        print("   关闭窗口继续...")
        
        root.mainloop()
        return True
        
    except Exception as e:
        print(f"❌ 图表测试失败: {e}")
        return False

def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("嵌入式图表功能验证")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        print("\n❌ 依赖检查失败，请先安装缺失的库")
        return False
    
    # 检查数据库
    if not check_database():
        print("\n❌ 数据库检查失败")
        return False
    
    # 检查应用文件
    if not check_application():
        print("\n❌ 应用文件检查失败")
        return False
    
    # 运行图表测试
    if not run_chart_test():
        print("\n❌ 图表测试失败")
        return False
    
    # 最终结果
    print("\n" + "=" * 60)
    print("✅ 所有检查通过！")
    print("=" * 60)
    print("\n嵌入式图表功能已就绪，可以正常使用！")
    print("\n启动方法:")
    print("  双击运行: 启动应用（高清版）.bat")
    print("\n使用方法:")
    print("  1. 登录应用")
    print("  2. 在首页点击图表按钮")
    print("  3. 图表将直接在应用内显示")
    print("\n" + "=" * 60)
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        input("\n按回车键退出...")
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        input("\n按回车键退出...")
        sys.exit(1)
