#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
英语词汇学习系统 - 增强版
- 单词编辑功能
- 首页数据图表
- 优化的单词本界面
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
import hashlib
import threading

# 尝试导入图表库
try:
    import matplotlib
    matplotlib.use('TkAgg')
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False
    CHART_AVAILABLE = True
except ImportError:
    CHART_AVAILABLE = False
    print("提示：未安装 matplotlib，图表功能不可用")
    print("安装方法: pip install matplotlib")

# 尝试导入语音库
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

class VocabularyApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("英语词汇学习系统（增强版）")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        self.db_path = "vocabulary.db"
        self.current_user = None
        self.review_words = []
        self.current_review_index = 0
        
        # 初始化语音引擎
        self.tts_engine = None
        if TTS_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)
                self.tts_engine.setProperty('volume', 0.9)
                voices = self.tts_engine.getProperty('voices')
                for voice in voices:
                    if 'english' in voice.name.lower():
                        self.tts_engine.setProperty('voice', voice.id)
                        break
            except:
                self.tts_engine = None
        
        self.init_database()
        self.show_login()

    def speak(self, text):
        """朗读文本"""
        if not self.tts_engine:
            return
        def _speak():
            try:
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except:
                pass
        thread = threading.Thread(target=_speak, daemon=True)
        thread.start()
        
    def init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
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
        return hashlib.sha256(password.encode()).hexdigest()
        
    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ==================== 登录注册 ====================
    
    def show_login(self):
        """登录界面"""
        self.clear_window()
        
        frame = ttk.Frame(self.root, padding="50")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title = "英语词汇学习系统（增强版）"
        if CHART_AVAILABLE:
            title += " 📊"
        if TTS_AVAILABLE:
            title += " 🔊"
        ttk.Label(frame, text=title, font=("Arial", 20, "bold")).grid(row=0, column=0, columnspan=2, pady=20)
        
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
        
        password_entry.bind('<Return>', lambda e: do_login())
        
    def show_register(self):
        """注册界面"""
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

    # ==================== 仪表盘（带图表） ====================
    
    def show_dashboard(self):
        """显示仪表盘（带图表）"""
        self.clear_window()
        
        # 顶部导航
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        welcome_text = f"欢迎, {self.current_user['username']}"
        ttk.Label(nav_frame, text=welcome_text, font=("Arial", 12)).pack(side="left")
        ttk.Button(nav_frame, text="退出登录", command=self.show_login).pack(side="right")
        
        # 主内容区（使用 PanedWindow 分割）
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill="both", expand=True, padx=10, pady=5)
        
        # 左侧：统计和按钮
        left_frame = ttk.Frame(main_paned, padding="10")
        main_paned.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="学习仪表盘", font=("Arial", 18, "bold")).pack(pady=10)
        
        # 获取统计数据
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=?", (self.current_user['id'],))
        total_words = cursor.fetchone()[0]
        
        today = datetime.now().date()
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=? AND next_review_date <= ?",
                      (self.current_user['id'], today))
        today_review = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=? AND mastery_level >= 2",
                      (self.current_user['id'],))
        mastered = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=? AND mastery_level = 1",
                      (self.current_user['id'],))
        learning = cursor.fetchone()[0]
        
        # 统计卡片
        stats_frame = ttk.Frame(left_frame)
        stats_frame.pack(pady=20)
        
        self.create_stat_card(stats_frame, "总单词数", total_words, 0, 0)
        self.create_stat_card(stats_frame, "今日待复习", today_review, 0, 1)
        self.create_stat_card(stats_frame, "已掌握", mastered, 1, 0)
        self.create_stat_card(stats_frame, "学习中", learning, 1, 1)
        
        # 功能按钮
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(pady=30)
        
        ttk.Button(btn_frame, text="开始复习", command=self.show_review, width=20).pack(pady=5)
        ttk.Button(btn_frame, text="单词管理", command=self.show_word_list, width=20).pack(pady=5)
        
        # 右侧：图表
        if CHART_AVAILABLE and total_words > 0:
            right_frame = ttk.Frame(main_paned, padding="10")
            main_paned.add(right_frame, weight=2)
            
            ttk.Label(right_frame, text="学习数据分析", font=("Arial", 14, "bold")).pack(pady=5)
            
            # 创建图表
            self.create_dashboard_charts(right_frame, cursor)
        
        conn.close()
        
    def create_stat_card(self, parent, title, value, row, col):
        """创建统计卡片"""
        card = ttk.LabelFrame(parent, text=title, padding="15")
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        ttk.Label(card, text=str(value), font=("Arial", 24, "bold")).pack()

    def create_dashboard_charts(self, parent, cursor):
        """创建仪表盘图表"""
        # 创建 Figure
        fig = Figure(figsize=(8, 6), dpi=80)
        
        # 图表1：掌握度分布（饼图）
        ax1 = fig.add_subplot(2, 2, 1)
        cursor.execute("""
            SELECT mastery_level, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY mastery_level
        """, (self.current_user['id'],))
        mastery_data = cursor.fetchall()
        
        if mastery_data:
            labels = []
            sizes = []
            colors = ['#ff9999', '#66b3ff', '#99ff99']
            mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
            
            for level, count in mastery_data:
                labels.append(mastery_names.get(level, '未知'))
                sizes.append(count)
            
            ax1.pie(sizes, labels=labels, colors=colors[:len(sizes)], autopct='%1.1f%%', startangle=90)
            ax1.set_title('掌握度分布')
        
        # 图表2：未来7天复习预测（柱状图）
        ax2 = fig.add_subplot(2, 2, 2)
        today = datetime.now().date()
        dates = []
        counts = []
        
        for i in range(7):
            date = today + timedelta(days=i)
            cursor.execute("""
                SELECT COUNT(*) 
                FROM user_word_progress 
                WHERE user_id=? AND next_review_date=?
            """, (self.current_user['id'], date))
            count = cursor.fetchone()[0]
            dates.append(f"{date.month}/{date.day}")
            counts.append(count)
        
        ax2.bar(dates, counts, color='#66b3ff')
        ax2.set_title('未来7天复习计划')
        ax2.set_xlabel('日期')
        ax2.set_ylabel('单词数')
        ax2.tick_params(axis='x', rotation=45)
        
        # 图表3：学习进度趋势（折线图）
        ax3 = fig.add_subplot(2, 2, 3)
        cursor.execute("""
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM user_word_progress
            WHERE user_id=?
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 7
        """, (self.current_user['id'],))
        progress_data = cursor.fetchall()
        
        if progress_data:
            progress_data.reverse()
            dates = [datetime.strptime(d[0], '%Y-%m-%d').strftime('%m/%d') for d in progress_data]
            counts = [d[1] for d in progress_data]
            
            ax3.plot(dates, counts, marker='o', color='#99ff99', linewidth=2)
            ax3.set_title('最近7天新增单词')
            ax3.set_xlabel('日期')
            ax3.set_ylabel('新增数')
            ax3.tick_params(axis='x', rotation=45)
            ax3.grid(True, alpha=0.3)
        
        # 图表4：复习次数分布（柱状图）
        ax4 = fig.add_subplot(2, 2, 4)
        cursor.execute("""
            SELECT repetition, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY repetition
            ORDER BY repetition
        """, (self.current_user['id'],))
        rep_data = cursor.fetchall()
        
        if rep_data:
            reps = [f"{r[0]}次" for r in rep_data]
            counts = [r[1] for r in rep_data]
            
            ax4.bar(reps, counts, color='#ffcc99')
            ax4.set_title('复习次数分布')
            ax4.set_xlabel('复习次数')
            ax4.set_ylabel('单词数')
        
        fig.tight_layout()
        
        # 嵌入到 Tkinter
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ==================== 单词管理（优化版，支持编辑） ====================
    
    def show_word_list(self):
        """显示单词列表（优化版）"""
        self.clear_window()
        
        # 顶部导航
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(nav_frame, text="← 返回仪表盘", command=self.show_dashboard).pack(side="left")
        ttk.Button(nav_frame, text="➕ 添加单词", command=self.show_add_word).pack(side="right", padx=5)
        
        # 主内容
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # 标题和搜索
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=5)
        
        ttk.Label(header_frame, text="我的单词本", font=("Arial", 16, "bold")).pack(side="left")
        
        # 搜索框
        search_frame = ttk.Frame(header_frame)
        search_frame.pack(side="right")
        
        ttk.Label(search_frame, text="搜索:").pack(side="left", padx=5)
        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=search_var, width=20)
        search_entry.pack(side="left")
        
        # 单词列表
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill="both", expand=True, pady=10)
        
        # 滚动条
        v_scrollbar = ttk.Scrollbar(tree_frame)
        v_scrollbar.pack(side="right", fill="y")
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # 表格
        columns = ("单词", "音标", "释义", "例句", "标签", "掌握度", "下次复习")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", 
                           yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        v_scrollbar.config(command=tree.yview)
        h_scrollbar.config(command=tree.xview)
        
        # 设置列
        tree.heading("单词", text="单词")
        tree.heading("音标", text="音标")
        tree.heading("释义", text="释义")
        tree.heading("例句", text="例句")
        tree.heading("标签", text="标签")
        tree.heading("掌握度", text="掌握度")
        tree.heading("下次复习", text="下次复习")
        
        tree.column("单词", width=100)
        tree.column("音标", width=100)
        tree.column("释义", width=200)
        tree.column("例句", width=200)
        tree.column("标签", width=100)
        tree.column("掌握度", width=80)
        tree.column("下次复习", width=100)
        
        tree.pack(fill="both", expand=True)
        
        # 加载数据
        def load_data(search_text=""):
            tree.delete(*tree.get_children())
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if search_text:
                cursor.execute("""
                    SELECT w.word, w.phonetic, w.definition, w.example, w.tags, 
                           p.mastery_level, p.next_review_date, w.id
                    FROM words w
                    JOIN user_word_progress p ON w.id = p.word_id
                    WHERE p.user_id = ? AND (w.word LIKE ? OR w.definition LIKE ?)
                    ORDER BY p.created_at DESC
                """, (self.current_user['id'], f"%{search_text}%", f"%{search_text}%"))
            else:
                cursor.execute("""
                    SELECT w.word, w.phonetic, w.definition, w.example, w.tags,
                           p.mastery_level, p.next_review_date, w.id
                    FROM words w
                    JOIN user_word_progress p ON w.id = p.word_id
                    WHERE p.user_id = ?
                    ORDER BY p.created_at DESC
                """, (self.current_user['id'],))
            
            mastery_map = {0: "未学", 1: "学习中", 2: "已掌握"}
            
            for row in cursor.fetchall():
                word, phonetic, definition, example, tags, mastery, next_date, word_id = row
                mastery_text = mastery_map.get(mastery, "未知")
                
                # 截断长文本
                def truncate(text, length=30):
                    if not text:
                        return ""
                    return text[:length] + "..." if len(text) > length else text
                
                tree.insert("", "end", values=(
                    word,
                    phonetic or "",
                    truncate(definition, 30),
                    truncate(example, 30),
                    tags or "",
                    mastery_text,
                    next_date or ""
                ), tags=(word_id,))
            
            conn.close()
        
        load_data()
        
        # 搜索功能
        def on_search(*args):
            load_data(search_var.get())
        
        search_var.trace('w', on_search)
        
        # 双击编辑
        def on_double_click(event):
            selected = tree.selection()
            if selected:
                word_id = tree.item(selected[0])['tags'][0]
                self.show_edit_word(word_id)
        
        tree.bind('<Double-1>', on_double_click)
        
        # 右键菜单
        def show_context_menu(event):
            selected = tree.selection()
            if not selected:
                return
            
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="✏️ 编辑", command=lambda: on_double_click(None))
            menu.add_command(label="🗑️ 删除", command=delete_word)
            if TTS_AVAILABLE:
                menu.add_separator()
                menu.add_command(label="🔊 朗读", command=speak_word)
            
            menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', show_context_menu)
        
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
                load_data(search_var.get())
                messagebox.showinfo("成功", "单词已删除")
        
        def speak_word():
            selected = tree.selection()
            if not selected:
                return
            word = tree.item(selected[0])['values'][0]
            self.speak(word)
        
        ttk.Button(btn_frame, text="✏️ 编辑选中", command=lambda: on_double_click(None)).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🗑️ 删除选中", command=delete_word).pack(side="left", padx=5)
        if TTS_AVAILABLE:
            ttk.Button(btn_frame, text="🔊 朗读", command=speak_word).pack(side="left", padx=5)

    def show_add_word(self):
        """添加单词"""
        self.clear_window()
        
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(nav_frame, text="← 返回单词列表", command=self.show_word_list).pack(side="left")
        
        main_frame = ttk.Frame(self.root, padding="30")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="添加新单词", font=("Arial", 16, "bold")).pack(pady=10)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="单词:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        word_entry = ttk.Entry(form_frame, width=40)
        word_entry.grid(row=0, column=1, padx=5, pady=5)
        
        if TTS_AVAILABLE:
            ttk.Button(form_frame, text="🔊", width=3,
                      command=lambda: self.speak(word_entry.get())).grid(row=0, column=2, padx=2)
        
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
                
                cursor.execute("""
                    INSERT INTO words (word, phonetic, definition, example, tags)
                    VALUES (?, ?, ?, ?, ?)
                """, (word, phonetic, definition, example, tags))
                
                word_id = cursor.lastrowid
                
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
        
        ttk.Button(form_frame, text="💾 保存", command=save_word, width=15).grid(row=5, column=1, pady=20)

    def show_edit_word(self, word_id):
        """编辑单词"""
        self.clear_window()
        
        # 获取单词数据
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT word, phonetic, definition, example, tags FROM words WHERE id=?", (word_id,))
        word_data = cursor.fetchone()
        conn.close()
        
        if not word_data:
            messagebox.showerror("错误", "单词不存在")
            self.show_word_list()
            return
        
        word, phonetic, definition, example, tags = word_data
        
        # 界面
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        ttk.Button(nav_frame, text="← 返回单词列表", command=self.show_word_list).pack(side="left")
        
        main_frame = ttk.Frame(self.root, padding="30")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="编辑单词", font=("Arial", 16, "bold")).pack(pady=10)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        ttk.Label(form_frame, text="单词:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        word_entry = ttk.Entry(form_frame, width=40)
        word_entry.insert(0, word)
        word_entry.grid(row=0, column=1, padx=5, pady=5)
        
        if TTS_AVAILABLE:
            ttk.Button(form_frame, text="🔊", width=3,
                      command=lambda: self.speak(word_entry.get())).grid(row=0, column=2, padx=2)
        
        ttk.Label(form_frame, text="音标:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        phonetic_entry = ttk.Entry(form_frame, width=40)
        phonetic_entry.insert(0, phonetic or "")
        phonetic_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="释义:").grid(row=2, column=0, sticky="ne", padx=5, pady=5)
        definition_text = scrolledtext.ScrolledText(form_frame, width=30, height=4)
        definition_text.insert("1.0", definition or "")
        definition_text.grid(row=2, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="例句:").grid(row=3, column=0, sticky="ne", padx=5, pady=5)
        example_text = scrolledtext.ScrolledText(form_frame, width=30, height=4)
        example_text.insert("1.0", example or "")
        example_text.grid(row=3, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="标签:").grid(row=4, column=0, sticky="e", padx=5, pady=5)
        tags_entry = ttk.Entry(form_frame, width=40)
        tags_entry.insert(0, tags or "")
        tags_entry.grid(row=4, column=1, padx=5, pady=5)
        
        def update_word():
            new_word = word_entry.get().strip()
            new_phonetic = phonetic_entry.get().strip()
            new_definition = definition_text.get("1.0", "end").strip()
            new_example = example_text.get("1.0", "end").strip()
            new_tags = tags_entry.get().strip()
            
            if not new_word or not new_definition:
                messagebox.showerror("错误", "单词和释义不能为空")
                return
                
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                
                cursor.execute("""
                    UPDATE words 
                    SET word=?, phonetic=?, definition=?, example=?, tags=?
                    WHERE id=?
                """, (new_word, new_phonetic, new_definition, new_example, new_tags, word_id))
                
                conn.commit()
                conn.close()
                
                messagebox.showinfo("成功", "单词更新成功！")
                self.show_word_list()
            except Exception as e:
                messagebox.showerror("错误", f"更新失败: {str(e)}")
        
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=5, column=1, pady=20)
        
        ttk.Button(btn_frame, text="💾 保存修改", command=update_word, width=15).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="❌ 取消", command=self.show_word_list, width=15).pack(side="left", padx=5)

    # ==================== 复习功能 ====================
    
    def show_review(self):
        """显示复习界面"""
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
        
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=10, pady=5)
        
        progress_text = f"进度: {self.current_review_index + 1}/{len(self.review_words)}"
        ttk.Label(nav_frame, text=progress_text).pack(side="left")
        ttk.Button(nav_frame, text="退出复习", command=self.show_dashboard).pack(side="right")
        
        card_frame = ttk.Frame(self.root, padding="50")
        card_frame.pack(expand=True)
        
        word_frame = ttk.Frame(card_frame)
        word_frame.pack(pady=20)
        
        ttk.Label(word_frame, text=word, font=("Arial", 32, "bold")).pack(side="left", padx=10)
        
        if TTS_AVAILABLE:
            ttk.Button(word_frame, text="🔊 朗读", 
                      command=lambda: self.speak(word)).pack(side="left")
        
        if phonetic:
            ttk.Label(card_frame, text=f"[{phonetic}]", font=("Arial", 14)).pack()
        
        answer_frame = ttk.Frame(card_frame)
        answer_frame.pack(pady=20)
        answer_frame.pack_forget()
        
        ttk.Label(answer_frame, text="释义:", font=("Arial", 12, "bold")).pack(anchor="w")
        ttk.Label(answer_frame, text=definition, wraplength=500, justify="left").pack(anchor="w", pady=5)
        
        if example:
            ttk.Label(answer_frame, text="例句:", font=("Arial", 12, "bold")).pack(anchor="w", pady=(10, 0))
            ttk.Label(answer_frame, text=example, wraplength=500, justify="left", foreground="gray").pack(anchor="w")
        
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
            new_repetition = current_repetition + 1
            interval_map = {1: 1, 2: 3, 3: 7, 4: 15, 5: 30}
            interval_days = interval_map.get(new_repetition, 30)
            next_review = today + timedelta(days=interval_days)
            mastery_level = 0 if new_repetition == 0 else (2 if new_repetition >= 5 else 1)
            
            cursor.execute("""
                UPDATE user_word_progress
                SET repetition = ?, interval_days = ?, next_review_date = ?,
                    last_review_date = ?, mastery_level = ?
                WHERE id = ?
            """, (new_repetition, interval_days, next_review, datetime.now(), mastery_level, progress_id))
        else:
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
    if not CHART_AVAILABLE:
        print("\n" + "="*60)
        print("  提示：图表功能需要安装 matplotlib")
        print("  安装命令: pip install matplotlib")
        print("  应用仍可正常使用，只是没有图表功能")
        print("="*60 + "\n")
    
    if not TTS_AVAILABLE:
        print("\n" + "="*60)
        print("  提示：语音功能需要安装 pyttsx3")
        print("  安装命令: pip install pyttsx3")
        print("  应用仍可正常使用，只是没有语音功能")
        print("="*60 + "\n")
    
    app = VocabularyApp()
    app.run()
