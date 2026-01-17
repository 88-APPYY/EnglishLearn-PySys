# -*- coding: utf-8 -*-
"""测试高清版图表生成"""
import sqlite3
import os
from pyecharts.charts import Pie, Bar, Line
from pyecharts import options as opts
from pyecharts.globals import ThemeType

db_path = 'vocabulary.db'

def test_pie_chart():
    """测试饼图生成"""
    print("测试饼图...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 获取用户ID
    cursor.execute("SELECT id FROM users LIMIT 1")
    user_id = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT mastery_level, COUNT(*) 
        FROM user_word_progress 
        WHERE user_id=? 
        GROUP BY mastery_level
    """, (user_id,))
    mastery_data = cursor.fetchall()
    conn.close()
    
    print(f"  掌握度数据: {mastery_data}")
    
    if mastery_data:
        mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
        data = [(mastery_names.get(level, '未知'), count) for level, count in mastery_data]
        
        pie = (
            Pie(init_opts=opts.InitOpts(theme=ThemeType.MACARONS))
            .add("掌握度", data, radius=["40%", "70%"])
            .set_global_opts(title_opts=opts.TitleOpts(title="单词掌握度分布"))
        )
        
        html_file = "test_pie.html"
        pie.render(html_file)
        print(f"  ✅ 饼图生成成功: {html_file}")
        return True
    else:
        print("  ❌ 无数据")
        return False

def test_bar_chart():
    """测试柱状图生成"""
    print("\n测试柱状图...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users LIMIT 1")
    user_id = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT 
            CASE 
                WHEN julianday('now') - julianday(last_review_date) > 7 THEN '需要复习'
                WHEN julianday('now') - julianday(last_review_date) > 3 THEN '即将复习'
                ELSE '最近已复习'
            END as status,
            COUNT(*) as count
        FROM user_word_progress
        WHERE user_id=? AND last_review_date IS NOT NULL
        GROUP BY status
    """, (user_id,))
    review_data = cursor.fetchall()
    conn.close()
    
    print(f"  复习数据: {review_data}")
    
    if review_data:
        categories = [row[0] for row in review_data]
        values = [row[1] for row in review_data]
        
        bar = (
            Bar(init_opts=opts.InitOpts(theme=ThemeType.MACARONS))
            .add_xaxis(categories)
            .add_yaxis("单词数", values)
            .set_global_opts(title_opts=opts.TitleOpts(title="复习计划"))
        )
        
        html_file = "test_bar.html"
        bar.render(html_file)
        print(f"  ✅ 柱状图生成成功: {html_file}")
        return True
    else:
        print("  ⚠️  无复习数据（这是正常的，如果单词还没有复习记录）")
        return True

def test_line_chart():
    """测试折线图生成"""
    print("\n测试折线图...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users LIMIT 1")
    user_id = cursor.fetchone()[0]
    
    cursor.execute("""
        SELECT DATE(created_at) as date, COUNT(*) as count
        FROM user_word_progress
        WHERE user_id=?
        GROUP BY DATE(created_at)
        ORDER BY date DESC
        LIMIT 7
    """, (user_id,))
    trend_data = cursor.fetchall()
    conn.close()
    
    print(f"  趋势数据: {trend_data}")
    
    if trend_data:
        dates = [row[0] for row in reversed(trend_data)]
        counts = [row[1] for row in reversed(trend_data)]
        
        line = (
            Line(init_opts=opts.InitOpts(theme=ThemeType.MACARONS))
            .add_xaxis(dates)
            .add_yaxis("新增单词", counts, is_smooth=True)
            .set_global_opts(title_opts=opts.TitleOpts(title="学习趋势"))
        )
        
        html_file = "test_line.html"
        line.render(html_file)
        print(f"  ✅ 折线图生成成功: {html_file}")
        return True
    else:
        print("  ❌ 无数据")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("高清版图表功能测试")
    print("=" * 50)
    
    results = []
    results.append(test_pie_chart())
    results.append(test_bar_chart())
    results.append(test_line_chart())
    
    print("\n" + "=" * 50)
    if all(results):
        print("✅ 所有测试通过！图表功能正常")
    else:
        print("⚠️  部分测试未通过，但这可能是因为数据不足")
    print("=" * 50)
