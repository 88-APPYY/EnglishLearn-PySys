#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量导入单词 - 支持 CSV/TXT 文件
"""

import sqlite3
import csv
from datetime import datetime
import os

def import_from_csv(csv_file, username):
    """
    从 CSV 文件导入单词
    CSV 格式: word,phonetic,definition,example,tags
    示例: hello,/həˈləʊ/,你好,Hello world,常用
    """
    if not os.path.exists(csv_file):
        print(f"❌ 文件不存在: {csv_file}")
        return
    
    conn = sqlite3.connect("vocabulary.db")
    cursor = conn.cursor()
    
    # 查找用户
    cursor.execute("SELECT id FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    
    if not user:
        print(f"❌ 用户 '{username}' 不存在")
        conn.close()
        return
    
    user_id = user[0]
    today = datetime.now().date()
    
    added = 0
    skipped = 0
    errors = 0
    
    print(f"开始导入 {csv_file}...\n")
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            
            # 跳过表头（如果有）
            first_row = next(reader, None)
            if first_row and first_row[0].lower() == 'word':
                pass  # 是表头，已跳过
            else:
                # 不是表头，处理这一行
                if first_row:
                    reader = [first_row] + list(reader)
            
            for row_num, row in enumerate(reader, start=2):
                if len(row) < 3:  # 至少需要 word, phonetic, definition
                    print(f"⚠️  第 {row_num} 行格式错误，跳过")
                    errors += 1
                    continue
                
                word = row[0].strip()
                phonetic = row[1].strip() if len(row) > 1 else ""
                definition = row[2].strip() if len(row) > 2 else ""
                example = row[3].strip() if len(row) > 3 else ""
                tags = row[4].strip() if len(row) > 4 else ""
                
                if not word or not definition:
                    print(f"⚠️  第 {row_num} 行：单词或释义为空，跳过")
                    errors += 1
                    continue
                
                try:
                    # 插入单词
                    cursor.execute("""
                        INSERT INTO words (word, phonetic, definition, example, tags)
                        VALUES (?, ?, ?, ?, ?)
                    """, (word, phonetic, definition, example, tags))
                    
                    word_id = cursor.lastrowid
                    
                    # 创建学习进度
                    cursor.execute("""
                        INSERT INTO user_word_progress (user_id, word_id, next_review_date)
                        VALUES (?, ?, ?)
                    """, (user_id, word_id, today))
                    
                    print(f"✓ {word}")
                    added += 1
                    
                except sqlite3.IntegrityError:
                    print(f"⊘ {word} (已存在)")
                    skipped += 1
                except Exception as e:
                    print(f"❌ {word}: {str(e)}")
                    errors += 1
        
        conn.commit()
        
    except Exception as e:
        print(f"\n❌ 导入失败: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
    
    print(f"\n{'='*50}")
    print(f"导入完成！")
    print(f"  成功: {added} 个")
    print(f"  跳过: {skipped} 个")
    print(f"  错误: {errors} 个")
    print(f"{'='*50}")

def import_from_txt(txt_file, username):
    """
    从 TXT 文件导入单词
    TXT 格式（每行一个单词，用 | 分隔）:
    hello|/həˈləʊ/|你好|Hello world|常用
    """
    if not os.path.exists(txt_file):
        print(f"❌ 文件不存在: {txt_file}")
        return
    
    conn = sqlite3.connect("vocabulary.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    
    if not user:
        print(f"❌ 用户 '{username}' 不存在")
        conn.close()
        return
    
    user_id = user[0]
    today = datetime.now().date()
    
    added = 0
    skipped = 0
    errors = 0
    
    print(f"开始导入 {txt_file}...\n")
    
    try:
        with open(txt_file, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, start=1):
                line = line.strip()
                if not line or line.startswith('#'):  # 跳过空行和注释
                    continue
                
                parts = line.split('|')
                if len(parts) < 3:
                    print(f"⚠️  第 {line_num} 行格式错误，跳过")
                    errors += 1
                    continue
                
                word = parts[0].strip()
                phonetic = parts[1].strip() if len(parts) > 1 else ""
                definition = parts[2].strip() if len(parts) > 2 else ""
                example = parts[3].strip() if len(parts) > 3 else ""
                tags = parts[4].strip() if len(parts) > 4 else ""
                
                if not word or not definition:
                    print(f"⚠️  第 {line_num} 行：单词或释义为空，跳过")
                    errors += 1
                    continue
                
                try:
                    cursor.execute("""
                        INSERT INTO words (word, phonetic, definition, example, tags)
                        VALUES (?, ?, ?, ?, ?)
                    """, (word, phonetic, definition, example, tags))
                    
                    word_id = cursor.lastrowid
                    
                    cursor.execute("""
                        INSERT INTO user_word_progress (user_id, word_id, next_review_date)
                        VALUES (?, ?, ?)
                    """, (user_id, word_id, today))
                    
                    print(f"✓ {word}")
                    added += 1
                    
                except sqlite3.IntegrityError:
                    print(f"⊘ {word} (已存在)")
                    skipped += 1
                except Exception as e:
                    print(f"❌ {word}: {str(e)}")
                    errors += 1
        
        conn.commit()
        
    except Exception as e:
        print(f"\n❌ 导入失败: {str(e)}")
        conn.rollback()
    finally:
        conn.close()
    
    print(f"\n{'='*50}")
    print(f"导入完成！")
    print(f"  成功: {added} 个")
    print(f"  跳过: {skipped} 个")
    print(f"  错误: {errors} 个")
    print(f"{'='*50}")

def create_sample_csv():
    """创建示例 CSV 文件"""
    sample_data = [
        ["word", "phonetic", "definition", "example", "tags"],
        ["hello", "/həˈləʊ/", "int. 你好", "Hello, how are you?", "常用,问候"],
        ["world", "/wɜːld/", "n. 世界", "Welcome to the world.", "常用"],
        ["study", "/ˈstʌdi/", "v. 学习", "I study English every day.", "学习,动词"],
    ]
    
    with open("示例单词.csv", 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(sample_data)
    
    print("✓ 已创建示例文件: 示例单词.csv")

def create_sample_txt():
    """创建示例 TXT 文件"""
    sample_data = """# 单词列表（每行格式：单词|音标|释义|例句|标签）
hello|/həˈləʊ/|int. 你好|Hello, how are you?|常用,问候
world|/wɜːld/|n. 世界|Welcome to the world.|常用
study|/ˈstʌdi/|v. 学习|I study English every day.|学习,动词
"""
    
    with open("示例单词.txt", 'w', encoding='utf-8') as f:
        f.write(sample_data)
    
    print("✓ 已创建示例文件: 示例单词.txt")

if __name__ == "__main__":
    print("="*60)
    print("  批量导入单词工具")
    print("="*60)
    print()
    
    if not os.path.exists("vocabulary.db"):
        print("❌ 数据库文件不存在，请先运行应用程序")
        input("\n按回车键退出...")
        exit(1)
    
    print("请选择操作：")
    print("1. 从 CSV 文件导入")
    print("2. 从 TXT 文件导入")
    print("3. 创建示例 CSV 文件")
    print("4. 创建示例 TXT 文件")
    print()
    
    choice = input("请输入选项 (1-4): ").strip()
    
    if choice == "3":
        create_sample_csv()
    elif choice == "4":
        create_sample_txt()
    elif choice in ["1", "2"]:
        username = input("\n请输入用户名: ").strip()
        if not username:
            print("❌ 用户名不能为空")
            input("\n按回车键退出...")
            exit(1)
        
        filename = input("请输入文件名: ").strip()
        if not filename:
            print("❌ 文件名不能为空")
            input("\n按回车键退出...")
            exit(1)
        
        print()
        if choice == "1":
            import_from_csv(filename, username)
        else:
            import_from_txt(filename, username)
    else:
        print("❌ 无效的选项")
    
    input("\n按回车键退出...")
