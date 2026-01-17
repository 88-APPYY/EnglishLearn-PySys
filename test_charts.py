#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""测试图表功能"""

import sqlite3
from datetime import datetime

# 检查数据库
db_path = "vocabulary.db"

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 检查是否有用户
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    print(f"✓ 用户数量: {user_count}")
    
    if user_count > 0:
        # 获取第一个用户
        cursor.execute("SELECT id, username FROM users LIMIT 1")
        user = cursor.fetchone()
        user_id = user[0]
        username = user[1]
        print(f"✓ 测试用户: {username} (ID: {user_id})")
        
        # 检查单词数量
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=?", (user_id,))
        word_count = cursor.fetchone()[0]
        print(f"✓ 单词数量: {word_count}")
        
        if word_count > 0:
            # 测试掌握度查询
            cursor.execute("""
                SELECT mastery_level, COUNT(*) 
                FROM user_word_progress 
                WHERE user_id=? 
                GROUP BY mastery_level
            """, (user_id,))
            mastery_data = cursor.fetchall()
            print(f"✓ 掌握度分布: {mastery_data}")
            
            # 测试复习计划查询
            today = datetime.now().date()
            cursor.execute("""
                SELECT COUNT(*) 
                FROM user_word_progress 
                WHERE user_id=? AND next_review_date=?
            """, (user_id, today))
            today_count = cursor.fetchone()[0]
            print(f"✓ 今日复习: {today_count}")
            
            print("\n✅ 数据库查询测试通过！")
            print("✅ 图表功能应该可以正常使用")
            print("\n提示：启动应用后点击图表按钮测试")
        else:
            print("\n⚠️  没有单词数据")
            print("建议：运行 '添加示例数据.bat' 添加测试数据")
    else:
        print("\n⚠️  没有用户")
        print("建议：先注册一个账号")
    
    conn.close()
    
except Exception as e:
    print(f"\n❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
