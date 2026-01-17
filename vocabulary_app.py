#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
英语词汇学习系统 - 单体应用版本
基于 Tkinter 的桌面应用
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
import hashlib
import json

class VocabularyApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("英语词汇学习系统")
        self.root.geometry("900x600")
        self.root.resizable(True, True)
        
        self.db_path = "vocabulary.db"
        self.current_user = None
        self.review_words = []
        self.current_review_index = 0
        
        # 初始化数据库
        self.init_database()
        
        # 显示登录界面
        self.show_login()
        
    def init_database(self):
        """初始化数据库表结构"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 用户表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status INTEGER DEFAULT 1
            )
        ''')
        
        # 单词表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS words (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                word TEXT NOT NULL,
                phonetic TEXT,
                definition TEXT,
                example TEXT,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 学习进度表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_word_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                word_id INTEGER NOT NULL,
                repetition INTEGER DEFAULT 0,
                interval_days INTEGER DEFAULT 1,
                next_review_date DATE,
                last_review_date TIMESTAMP,
                mastery_level INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, word_id),
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(word_id) REFERENCES words(id)
            )
        ''')
        
        conn.commit()
        conn.close()
        
    def hash_password(self, password):
        """简单的密码哈希"""
        return hashlib.sha256(password.encode()).hexdigest()
        
    def clear_window(self):
        """清空窗口内容"""
        for widget in self.root.winfo_children():
            widget.destroy()
            
    # ==================== 登录注册界面 ====================
    
    def show_login(self):
        """显示登录界面"""
        self.clear_window()
        
        frame = ttk.Frame(self.root, padding="50")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        ttk.Label(frame, text="英语词汇学习系统", font=("Arial", 20, "bold")).grid(row=0, column=0, columnspan=2, pady=20)
        
        ttk.Label(frame, text="用户名:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        username_entry = ttk.Entry(frame, width=25)
        username_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(frame, text="密码:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        password_entry = ttk.Entry(frame, width=25, show="*")
        password_entry.grid(row=2, column=1, padx=5, pady=5)
        
        def do_login():
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            
            if not username or not password:
                messagebox.showerror("错误", "请输入用户名和密码")
                return
                
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id, username FROM users WHERE username=? AND password_hash=?",
                          (username, self.hash_password(password)))
            user = cursor.fetchone()
            conn.close()
            
            if user:
                self.current_user = {"id": user[0], "username": user[1]}
                self.show_dashboard()
            else:
                messagebox.showerror("错误", "用户名或密码错误")
        
        ttk.Button(frame, text="登录", command=do_login, width=12).grid(row=3, column=0, pady=20)
        ttk.Button(frame, text="注册", command=self.show_register, width=12).grid(row=3, column=1, pady=20)
        
        # 绑定回车键
        password_entry.bind('<Return>', lambda e: do_login())
        
    def show_register(self):
        """显示注册界面"""
        self.clear_window()
        
        frame = ttk.Frame(self.root, padding="50")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        ttk.Label(frame, text="用户注册", font=("Arial", 18, "bold")).grid(row=0, column=0, columnspan=2, pady=20)
        
        ttk.Label(frame, text="用户名:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        username_entry = ttk.Entry(frame, width=25)
        username_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(frame, text="邮箱:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        email_entry = ttk.Entry(frame, width=25)
        email_entry.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(frame, text="密码:").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        password_entry = ttk.Entry(frame, width=25, show="*")
        password_entry.grid(row=3, column=1, padx=5, pady=5)
        
        def do_register():
            username = username_entry.get().strip()
            email = email_entry.get().strip()
            password = password_entry.get().strip()
            
            if not username or not email or not password:
                messagebox.showerror("错误", "请填写所有字段")
                return
                
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                              (username, email, self.hash_password(password)))
                conn.commit()
                conn.close()
                messagebox.showinfo("成功", "注册成功！请登录")
                self.show_login()
            except sqlite3.IntegrityError:
                messagebox.showerror("错误", "用户名或邮箱已存在")
        
        ttk.Button(frame, text="注册", command=do_register, width=12).grid(row=4, column=0, pady=20)
        ttk.Button(frame, text="返回登录", command=self.show_login, width=12).grid(row=4, column=1, pady=20)
        
    # ==================== 仪表盘界面 ====================
    
    def show_dashboard(self):
        """显示仪表盘"""
        self.clear_window()
        
        # 顶部导航栏
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(nav_frame, text=f"欢迎, {self.current_user['username']}", font=("Arial", 12)).pack(side="left")
        ttk.Button(nav_frame, text="退出登录", command=self.show_login).pack(side="right")
        
        # 主内容区
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="学习仪表盘", font=("Arial", 18, "bold")).pack(pady=10)
        
        # 统计信息
        stats_frame = ttk.Frame(main_frame)
        stats_frame.pack(pady=20)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 总单词数
        cursor.execute("""
            SELECT COUNT(*) FROM user_word_progress WHERE user_id=?
        """, (self.current_user['id'],))
        total_words = cursor.fetchone()[0]
        
        # 今日待复习
        today = datetime.now().date()
        cursor.execute("""
            SELECT COUNT(*) FROM user_word_progress 
            WHERE user_id=? AND next_review_date <= ?
        """, (self.current_user['id'], today))
        today_review = cursor.fetchone()[0]
        
        # 已掌握单词
        cursor.execute("""
            SELECT COUNT(*) FROM user_word_progress 
            WHERE user_id=? AND mastery_level >= 2
        """, (self.current_user['id'],))
        mastered = cursor.fetchone()[0]
        
        conn.close()
        
        # 显示统计卡片
        card_frame = ttk.Frame(stats_frame)
        card_frame.pack()
        
        self.create_stat_card(card_frame, "总单词数", total_words, 0)
        self.create_stat_card(card_frame, "今日待复习", today_review, 1)
        self.create_stat_card(card_frame, "已掌握", mastered, 2)
        
        # 功能按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=30)
        
        ttk.Button(btn_frame, text="开始复习", command=self.show_review, width=20).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="单词管理", command=self.show_word_list, width=20).pack(side="left", padx=10)
        
    def create_stat_card(self, parent, title, value, col):
        """创建统计卡片"""
        card = ttk.LabelFrame(parent, text=title, padding="20")
        card.grid(row=0, column=col, padx=15)
        ttk.Label(card, text=str(value), font=("Arial", 24, "bold")).pack()
        
    # ==================== 单词管理界面 ====================
    
    def show_word_list(self):
        """显示单词列表"""
        self.clear_window()
        
        # 顶部导航
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(nav_frame, text="← 返回仪表盘", command=self.show_dashboard).pack(side="left")
        ttk.Button(nav_frame, text="添加单词", command=self.show_add_word).pack(side="right")
        
        # 主内容
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="我的单词本", font=("Arial", 16, "bold")).pack(pady=10)
        
        # 单词列表
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill="both", expand=True)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side="right", fill="y")
        
        # 表格
        columns = ("单词", "音标", "释义", "掌握度", "下次复习")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", yscrollcommand=scrollbar.set)
        scrollbar.config(command=tree.yview)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        tree.pack(fill="both", expand=True)
        
        # 加载数据
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT w.word, w.phonetic, w.definition, p.mastery_level, p.next_review_date, w.id
            FROM words w
            JOIN user_word_progress p ON w.id = p.word_id
            WHERE p.user_id = ?
            ORDER BY p.created_at DESC
        """, (self.current_user['id'],))
        
        mastery_map = {0: "未学", 1: "学习中", 2: "已掌握"}
        
        for row in cursor.fetchall():
            word, phonetic, definition, mastery, next_date, word_id = row
            mastery_text = mastery_map.get(mastery, "未知")
            tree.insert("", "end", values=(word, phonetic or "", definition[:30] + "..." if len(definition) > 30 else definition, 
                                          mastery_text, next_date or ""), tags=(word_id,))
        
        conn.close()
        
        # 操作按钮
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)
        
        def delete_word():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("提示", "请选择要删除的单词")
                return
                
            if messagebox.askyesno("确认", "确定要删除这个单词吗？"):
                word_id = tree.item(selected[0])['tags'][0]
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM user_word_progress WHERE word_id=? AND user_id=?", 
                              (word_id, self.current_user['id']))
                conn.commit()
                conn.close()
                self.show_word_list()
        
        ttk.Button(btn_frame, text="删除选中", command=delete_word).pack()
        
    def show_add_word(self):
        """显示添加单词界面"""
        self.clear_window()
        
        # 顶部导航
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(nav_frame, text="← 返回单词列表", command=self.show_word_list).pack(side="left")
        
        # 主内容
        main_frame = ttk.Frame(self.root, padding="30")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="添加新单词", font=("Arial", 16, "bold")).pack(pady=10)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="单词:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        word_entry = ttk.Entry(form_frame, width=40)
        word_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="音标:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        phonetic_entry = ttk.Entry(form_frame, width=40)
        phonetic_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="释义:").grid(row=2, column=0, sticky="ne", padx=5, pady=5)
        definition_text = scrolledtext.ScrolledText(form_frame, width=30, height=4)
        definition_text.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="例句:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
        example_text = scrolledtext.ScrolledText(form_frame, width=30, height=4)
        example_text.grid(row=3, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="标签:").grid(row=4, column=0, sticky="e", padx=5, pady=5)
        tags_entry = ttk.Entry(form_frame, width=40)
        tags_entry.grid(row=4, column=1, padx=5, pady=5)
        
        def save_word():
            word = word_entry.get().strip()
            phonetic = phonetic_entry.get().strip()
            definition = definition_text.get("1.0", "end").strip()
            example = example_text.get("1.0", "end").strip()
            tags = tags_entry.get().strip()
            
            if not word or not definition:
                messagebox.showerror("错误", "单词和释义不能为空")
                return
                
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                # 插入单词
                cursor.execute("""
                    INSERT INTO words (word, phonetic, definition, example, tags)
                    VALUES (?, ?, ?, ?, ?)
                """, (word, phonetic, definition, example, tags))
                
                word_id = cursor.lastrowid
                
                # 创建学习进度
                today = datetime.now().date()
                cursor.execute("""
                    INSERT INTO user_word_progress (user_id, word_id, next_review_date)
                    VALUES (?, ?, ?)
                """, (self.current_user['id'], word_id, today))
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("成功", "单词添加成功！")
                self.show_word_list()
            except Exception as e:
                messagebox.showerror("错误", f"添加失败: {str(e)}")
        
        ttk.Button(form_frame, text="保存", command=save_word, width=15).grid(row=5, column=1, pady=20)
        
    # ==================== 复习界面 ====================
    
    def show_review(self):
        """显示复习界面"""
        # 获取今日待复习单词
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        today = datetime.now().date()
        
        cursor.execute("""
            SELECT w.id, w.word, w.phonetic, w.definition, w.example, p.id as progress_id, p.repetition
            FROM words w
            JOIN user_word_progress p ON w.id = p.word_id
            WHERE p.user_id = ? AND p.next_review_date <= ?
            ORDER BY p.next_review_date
        """, (self.current_user['id'], today))
        
        self.review_words = cursor.fetchall()
        conn.close()
        
        if not self.review_words:
            messagebox.showinfo("提示", "今天没有需要复习的单词！")
            self.show_dashboard()
            return
            
        self.current_review_index = 0
        self.show_review_card()
        
    def show_review_card(self):
        """显示复习卡片"""
        if self.current_review_index >= len(self.review_words):
            messagebox.showinfo("完成", "今日复习完成！")
            self.show_dashboard()
            return
            
        self.clear_window()
        
        word_data = self.review_words[self.current_review_index]
        word_id, word, phonetic, definition, example, progress_id, repetition = word_data
        
        # 顶部进度
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        progress_text = f"进度: {self.current_review_index + 1}/{len(self.review_words)}"
        ttk.Label(nav_frame, text=progress_text).pack(side="left")
        ttk.Button(nav_frame, text="退出复习", command=self.show_dashboard).pack(side="right")
        
        # 卡片区域
        card_frame = ttk.Frame(self.root, padding="50")
        card_frame.pack(expand=True)
        
        # 单词显示
        ttk.Label(card_frame, text=word, font=("Arial", 32, "bold")).pack(pady=20)
        
        if phonetic:
            ttk.Label(card_frame, text=f"[{phonetic}]", font=("Arial", 14)).pack()
        
        # 答案区域（初始隐藏）
        answer_frame = ttk.Frame(card_frame)
        answer_frame.pack(pady=20)
        answer_frame.pack_forget()  # 初始隐藏
        
        ttk.Label(answer_frame, text="释义:", font=("Arial", 12, "bold")).pack(anchor="w")
        ttk.Label(answer_frame, text=definition, wraplength=500, justify="left").pack(anchor="w", pady=5)
        
        if example:
            ttk.Label(answer_frame, text="例句:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10, 0))
            ttk.Label(answer_frame, text=example, wraplength=500, justify="left", foreground="gray").pack(anchor="w")
        
        # 按钮区域
        btn_frame = ttk.Frame(card_frame)
        btn_frame.pack(pady=30)
        
        show_btn = ttk.Button(btn_frame, text="显示答案", width=15)
        show_btn.pack()
        
        result_frame = ttk.Frame(btn_frame)
        
        def show_answer():
            answer_frame.pack(pady=20)
            show_btn.pack_forget()
            result_frame.pack(pady=10)
        
        def submit_result(remembered):
            self.update_progress(progress_id, repetition, remembered)
            self.current_review_index += 1
            self.show_review_card()
        
        show_btn.config(command=show_answer)
        
        ttk.Button(result_frame, text="记得 ✓", command=lambda: submit_result(True), width=12).pack(side="left", padx=5)
        ttk.Button(result_frame, text="忘了 ✗", command=lambda: submit_result(False), width=12).pack(side="left", padx=5)
        
    def update_progress(self, progress_id, current_repetition, remembered):
        """更新学习进度"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        today = datetime.now().date()
        
        if remembered:
            # 记得：增加重复次数，延长间隔
            new_repetition = current_repetition + 1
            
            # 间隔算法: 1 → 3 → 7 → 15 → 30 天
            interval_map = {1: 1, 2: 3, 3: 7, 4: 15, 5: 30}
            interval_days = interval_map.get(new_repetition, 30)
            
            next_review = today + timedelta(days=interval_days)
            
            # 掌握度: 0=未学, 1=学习中, 2=已掌握
            mastery_level = 0 if new_repetition == 0 else (2 if new_repetition >= 5 else 1)
            
            cursor.execute("""
                UPDATE user_word_progress
                SET repetition = ?, interval_days = ?, next_review_date = ?,
                    last_review_date = ?, mastery_level = ?
                WHERE id = ?
            """, (new_repetition, interval_days, next_review, datetime.now(), mastery_level, progress_id))
        else:
            # 忘了：重置进度，明天再复习
            next_review = today + timedelta(days=1)
            
            cursor.execute("""
                UPDATE user_word_progress
                SET repetition = 0, interval_days = 1, next_review_date = ?,
                    last_review_date = ?, mastery_level = 0
                WHERE id = ?
            """, (next_review, datetime.now(), progress_id))
        
        conn.commit()
        conn.close()
        
    def run(self):
        """运行应用"""
        self.root.mainloop()

if __name__ == "__main__":
    app = VocabularyApp()
    app.run()
