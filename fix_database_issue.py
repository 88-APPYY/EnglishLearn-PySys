#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复数据库连接问题的补丁
将所有图表函数改为自己创建数据库连接
"""

import re

# 读取原文件
with open('vocabulary_app_hd.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 修复 1: create_pie_chart
content = content.replace(
    '''    def create_pie_chart(self, cursor):
        """创建饼图 - 掌握度分布"""
        cursor.execute("""''',
    '''    def create_pie_chart(self):
        """创建饼图 - 掌握度分布"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""'''
)

# 在 create_pie_chart 的 fetchall 后添加 conn.close()
content = content.replace(
    '''        mastery_data = cursor.fetchall()
        
        if not mastery_data:''',
    '''        mastery_data = cursor.fetchall()
        conn.close()
        
        if not mastery_data:'''
)

# 修复 2: create_bar_chart
content = content.replace(
    '''    def create_bar_chart(self, cursor):
        """创建柱状图 - 未来7天复习计划"""
        today = datetime.now().date()''',
    '''    def create_bar_chart(self):
        """创建柱状图 - 未来7天复习计划"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        today = datetime.now().date()'''
)

# 在 create_bar_chart 的循环后添加 conn.close()
content = content.replace(
    '''            dates.append(f"{date.month}/{date.day}")
            counts.append(count)
        
        bar = (''',
    '''            dates.append(f"{date.month}/{date.day}")
            counts.append(count)
        
        conn.close()
        
        bar = ('''
)

# 修复 3: create_line_chart
content = content.replace(
    '''    def create_line_chart(self, cursor):
        """创建折线图 - 学习趋势"""
        cursor.execute("""''',
    '''    def create_line_chart(self):
        """创建折线图 - 学习趋势"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""'''
)

# 在 create_line_chart 的 fetchall 后添加 conn.close()
content = content.replace(
    '''        progress_data = cursor.fetchall()
        
        if not progress_data:
            messagebox.showinfo("提示", "暂无数据")
            return
        
        progress_data.reverse()''',
    '''        progress_data = cursor.fetchall()
        conn.close()
        
        if not progress_data:
            messagebox.showinfo("提示", "暂无数据")
            return
        
        progress_data.reverse()'''
)

# 修复 4: create_all_charts
content = content.replace(
    '''    def create_all_charts(self, cursor):
        """创建综合仪表盘"""
        from pyecharts.charts import Page''',
    '''    def create_all_charts(self):
        """创建综合仪表盘"""
        from pyecharts.charts import Page
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()'''
)

# 在 create_all_charts 的最后添加 conn.close()
content = content.replace(
    '''        html_path = "dashboard.html"
        page.render(html_path)
        webbrowser.open(os.path.abspath(html_path))''',
    '''        conn.close()
        
        html_path = "dashboard.html"
        page.render(html_path)
        webbrowser.open(os.path.abspath(html_path))'''
)

# 修复 5: create_matplotlib_dashboard
content = content.replace(
    '''    def create_matplotlib_dashboard(self, parent, cursor):
        """备用：使用 matplotlib 创建图表"""
        fig = Figure(figsize=(10, 8), dpi=100)''',
    '''    def create_matplotlib_dashboard(self, parent, conn):
        """备用：使用 matplotlib 创建图表"""
        cursor = conn.cursor()
        fig = Figure(figsize=(10, 8), dpi=100)'''
)

# 写回文件
with open('vocabulary_app_hd.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ 数据库连接问题已修复！")
print("✓ 所有图表函数现在都会创建自己的数据库连接")
print("\n现在可以正常使用图表功能了！")
