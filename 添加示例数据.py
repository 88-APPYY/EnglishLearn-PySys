#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加示例单词数据
运行此脚本可以快速添加一些示例单词用于测试
"""

import sqlite3
from datetime import datetime

# 示例单词数据
SAMPLE_WORDS = [
    {
        "word": "hello",
        "phonetic": "/həˈləʊ/",
        "definition": "int. 你好；喂（表示问候或引起注意）",
        "example": "Hello! How are you today?",
        "tags": "常用,问候"
    },
    {
        "word": "world",
        "phonetic": "/wɜːld/",
        "definition": "n. 世界；地球；领域",
        "example": "Welcome to the world of programming.",
        "tags": "常用"
    },
    {
        "word": "study",
        "phonetic": "/ˈstʌdi/",
        "definition": "v. 学习；研究 n. 学习；研究",
        "example": "I study English every day.",
        "tags": "学习,动词"
    },
    {
        "word": "book",
        "phonetic": "/bʊk/",
        "definition": "n. 书；书籍 v. 预订",
        "example": "This is a very interesting book.",
        "tags": "常用,名词"
    },
    {
        "word": "computer",
        "phonetic": "/kəmˈpjuːtə/",
        "definition": "n. 计算机；电脑",
        "example": "I use a computer for work every day.",
        "tags": "科技,名词"
    },
    {
        "word": "learn",
        "phonetic": "/lɜːn/",
        "definition": "v. 学习；学会；得知",
        "example": "We learn something new every day.",
        "tags": "学习,动词"
    },
    {
        "word": "language",
        "phonetic": "/ˈlæŋɡwɪdʒ/",
        "definition": "n. 语言；语言文字",
        "example": "English is an international language.",
        "tags": "学习,名词"
    },
    {
        "word": "practice",
        "phonetic": "/ˈpræktɪs/",
        "definition": "n. 练习；实践 v. 练习；实践",
        "example": "Practice makes perfect.",
        "tags": "学习"
    },
    {
        "word": "remember",
        "phonetic": "/rɪˈmembə/",
        "definition": "v. 记得；记住；回忆起",
        "example": "I can't remember his name.",
        "tags": "记忆,动词"
    },
    {
        "word": "vocabulary",
        "phonetic": "/vəˈkæbjələri/",
        "definition": "n. 词汇；词汇量",
        "example": "Reading helps expand your vocabulary.",
        "tags": "学习,名词"
    },
    {
        "word": "apple",
        "phonetic": "/ˈæpl/",
        "definition": "n. 苹果；苹果树",
        "example": "An apple a day keeps the doctor away.",
        "tags": "水果,名词"
    },
    {
        "word": "happy",
        "phonetic": "/ˈhæpi/",
        "definition": "adj. 快乐的；幸福的；高兴的",
        "example": "I am very happy to see you.",
        "tags": "情感,形容词"
    },
    {
        "word": "friend",
        "phonetic": "/frend/",
        "definition": "n. 朋友；友人",
        "example": "He is my best friend.",
        "tags": "常用,名词"
    },
    {
        "word": "time",
        "phonetic": "/taɪm/",
        "definition": "n. 时间；时刻；次数",
        "example": "What time is it now?",
        "tags": "常用,名词"
    },
    {
        "word": "good",
        "phonetic": "/ɡʊd/",
        "definition": "adj. 好的；优秀的；有益的",
        "example": "That's a good idea!",
        "tags": "常用,形容词"
    }
]

def add_sample_words(username):
    """为指定用户添加示例单词"""
    try:
        conn = sqlite3.connect("vocabulary.db")
        cursor = conn.cursor()
        
        # 查找用户
        cursor.execute("SELECT id FROM users WHERE username=?", (username,))
        user = cursor.fetchone()
        
        if not user:
            print(f"❌ 错误：用户 '{username}' 不存在")
            print("请先在应用中注册该用户")
            conn.close()
            return
        
        user_id = user[0]
        today = datetime.now().date()
        added_count = 0
        skipped_count = 0
        
        print(f"正在为用户 '{username}' 添加示例单词...\n")
        
        for word_data in SAMPLE_WORDS:
            try:
                # 插入单词
                cursor.execute("""
                    INSERT INTO words (word, phonetic, definition, example, tags)
                    VALUES (?, ?, ?, ?, ?)
                """, (word_data["word"], word_data["phonetic"], word_data["definition"],
                      word_data["example"], word_data["tags"]))
                
                word_id = cursor.lastrowid
                
                # 创建学习进度
                cursor.execute("""
                    INSERT INTO user_word_progress (user_id, word_id, next_review_date)
                    VALUES (?, ?, ?)
                """, (user_id, word_id, today))
                
                print(f"✓ 已添加: {word_data['word']}")
                added_count += 1
                
            except sqlite3.IntegrityError:
                print(f"⊘ 跳过: {word_data['word']} (已存在)")
                skipped_count += 1
        
        conn.commit()
        conn.close()
        
        print(f"\n{'='*50}")
        print(f"✅ 完成！")
        print(f"   新增: {added_count} 个单词")
        if skipped_count > 0:
            print(f"   跳过: {skipped_count} 个单词（已存在）")
        print(f"{'='*50}")
        print(f"\n现在可以启动应用开始学习了！")
        
    except Exception as e:
        print(f"❌ 错误: {str(e)}")

if __name__ == "__main__":
    print("="*50)
    print("  英语词汇学习系统 - 添加示例数据")
    print("="*50)
    print()
    
    # 检查数据库是否存在
    import os
    if not os.path.exists("vocabulary.db"):
        print("❌ 错误：数据库文件不存在")
        print("请先运行应用程序创建数据库")
        input("\n按回车键退出...")
        exit(1)
    
    username = input("请输入用户名: ").strip()
    
    if not username:
        print("❌ 用户名不能为空")
        input("\n按回车键退出...")
        exit(1)
    
    print()
    add_sample_words(username)
    
    input("\n按回车键退出...")
