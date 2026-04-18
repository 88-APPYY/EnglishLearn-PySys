#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
英语词汇学习系统 - 高清版
- 高 DPI 支持
- ECharts 风格图表
- 优化的视觉体验
"""

import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
import hashlib
import threading
import webbrowser
import os

# 尝试导入 plotly（优先使用，支持交互式缩放和悬停详情）
try:
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    import plotly.io as pio
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    print("提示：未安装 plotly，将尝试使用 pyecharts")
    print("安装方法: pip install plotly")

# 尝试导入 pyecharts
try:
    from pyecharts import options as opts
    from pyecharts.charts import Pie, Bar, Line
    from pyecharts.globals import ThemeType
    ECHARTS_AVAILABLE = True
except ImportError:
    ECHARTS_AVAILABLE = False
    if not PLOTLY_AVAILABLE:
        print("提示：未安装 pyecharts，将使用 matplotlib")
        print("安装方法: pip install pyecharts")

# 尝试导入 matplotlib（备用）
try:
    import matplotlib
    matplotlib.use('TkAgg')
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.pyplot as plt
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
    plt.rcParams['axes.unicode_minus'] = False
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

# 尝试导入语音库
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

class VocabularyApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("英语词汇学习系统（高清版）")
        
        # 高 DPI 支持（Windows）
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except:
            pass
        
        # 先更新窗口以获取正确的屏幕尺寸
        self.root.update_idletasks()
        
        # 获取屏幕尺寸
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # 设置窗口大小为屏幕的 75%（更保守）
        window_width = min(int(screen_width * 0.75), 1400)
        window_height = min(int(screen_height * 0.75), 900)
        
        # 居中显示
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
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
        
        # 配置样式
        self.setup_styles()
        
        self.init_database()
        self.show_login()
        
    def setup_styles(self):
        """配置高清样式"""
        style = ttk.Style()
        
        # 尝试使用现代主题
        try:
            style.theme_use('clam')
        except:
            pass
        
        # 配置颜色
        bg_color = '#f5f5f5'
        fg_color = '#333333'
        
        try:
            style.configure('TFrame', background=bg_color)
            style.configure('TLabel', background=bg_color, foreground=fg_color, font=('Microsoft YaHei UI', 10))
            style.configure('Title.TLabel', font=('Microsoft YaHei UI', 18, 'bold'))
            style.configure('Subtitle.TLabel', font=('Microsoft YaHei UI', 14, 'bold'))
            style.configure('TButton', font=('Microsoft YaHei UI', 10), padding=10)
            style.configure('Accent.TButton', font=('Microsoft YaHei UI', 10, 'bold'))
        except:
            # 如果字体不可用，使用默认字体
            style.configure('TLabel', font=('Arial', 10))
            style.configure('Title.TLabel', font=('Arial', 18, 'bold'))
            style.configure('Subtitle.TLabel', font=('Arial', 14, 'bold'))
        
        self.root.configure(bg=bg_color)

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
        
        frame = ttk.Frame(self.root, padding="80")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title = "英语词汇学习系统"
        if ECHARTS_AVAILABLE:
            title += " 📊 HD"
        ttk.Label(frame, text=title, style='Title.TLabel').grid(row=0, column=0, columnspan=2, pady=30)
        
        ttk.Label(frame, text="用户名:", font=('Microsoft YaHei UI', 11)).grid(row=1, column=0, sticky="e", padx=10, pady=10)
        username_entry = ttk.Entry(frame, width=30, font=('Microsoft YaHei UI', 11))
        username_entry.grid(row=1, column=1, padx=10, pady=10)
        
        ttk.Label(frame, text="密码:", font=('Microsoft YaHei UI', 11)).grid(row=2, column=0, sticky="e", padx=10, pady=10)
        password_entry = ttk.Entry(frame, width=30, show="*", font=('Microsoft YaHei UI', 11))
        password_entry.grid(row=2, column=1, padx=10, pady=10)
        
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
        
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=30)
        
        ttk.Button(btn_frame, text="登录", command=do_login, width=15, style='Accent.TButton').pack(side="left", padx=10)
        ttk.Button(btn_frame, text="注册", command=self.show_register, width=15).pack(side="left", padx=10)
        
        password_entry.bind('<Return>', lambda e: do_login())
        
    def show_register(self):
        """注册界面"""
        self.clear_window()
        
        frame = ttk.Frame(self.root, padding="80")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        ttk.Label(frame, text="用户注册", style='Title.TLabel').grid(row=0, column=0, columnspan=2, pady=30)
        
        ttk.Label(frame, text="用户名:", font=('Microsoft YaHei UI', 11)).grid(row=1, column=0, sticky="e", padx=10, pady=10)
        username_entry = ttk.Entry(frame, width=30, font=('Microsoft YaHei UI', 11))
        username_entry.grid(row=1, column=1, padx=10, pady=10)
        
        ttk.Label(frame, text="邮箱:", font=('Microsoft YaHei UI', 11)).grid(row=2, column=0, sticky="e", padx=10, pady=10)
        email_entry = ttk.Entry(frame, width=30, font=('Microsoft YaHei UI', 11))
        email_entry.grid(row=2, column=1, padx=10, pady=10)
        
        ttk.Label(frame, text="密码:", font=('Microsoft YaHei UI', 11)).grid(row=3, column=0, sticky="e", padx=10, pady=10)
        password_entry = ttk.Entry(frame, width=30, show="*", font=('Microsoft YaHei UI', 11))
        password_entry.grid(row=3, column=1, padx=10, pady=10)
        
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
        
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=30)
        
        ttk.Button(btn_frame, text="注册", command=do_register, width=15, style='Accent.TButton').pack(side="left", padx=10)
        ttk.Button(btn_frame, text="返回登录", command=self.show_login, width=15).pack(side="left", padx=10)

    # ==================== 仪表盘（ECharts 风格） ====================
    
    def show_dashboard(self):
        """显示仪表盘"""
        self.clear_window()
        
        # 顶部导航
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=20, pady=10)
        
        ttk.Label(nav_frame, text=f"欢迎, {self.current_user['username']}", 
                 font=('Microsoft YaHei UI', 12, 'bold')).pack(side="left")
        ttk.Button(nav_frame, text="退出登录", command=self.show_login).pack(side="right")
        
        # 主内容区
        main_paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        main_paned.pack(fill="both", expand=True, padx=20, pady=10)
        
        # 左侧：统计
        left_frame = ttk.Frame(main_paned, padding="20")
        main_paned.add(left_frame, weight=1)
        
        ttk.Label(left_frame, text="学习仪表盘", style='Subtitle.TLabel').pack(pady=15)
        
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
        stats_frame.pack(pady=20, fill="both", expand=True)
        
        self.create_hd_stat_card(stats_frame, "总单词数", total_words, "📚", 0, 0)
        self.create_hd_stat_card(stats_frame, "今日待复习", today_review, "📝", 0, 1)
        self.create_hd_stat_card(stats_frame, "已掌握", mastered, "✅", 1, 0)
        self.create_hd_stat_card(stats_frame, "学习中", learning, "📖", 1, 1)
        
        # 功能按钮
        btn_frame = ttk.Frame(left_frame)
        btn_frame.pack(pady=30)
        
        ttk.Button(btn_frame, text="🎯 开始复习", command=self.show_review, 
                  width=25, style='Accent.TButton').pack(pady=10)
        ttk.Button(btn_frame, text="📚 单词管理", command=self.show_word_list, 
                  width=25).pack(pady=10)
        
        # 右侧：图表
        if (PLOTLY_AVAILABLE or ECHARTS_AVAILABLE or MATPLOTLIB_AVAILABLE) and total_words > 0:
            right_frame = ttk.Frame(main_paned, padding="20")
            main_paned.add(right_frame, weight=2)
            
            ttk.Label(right_frame, text="学习数据分析", style='Subtitle.TLabel').pack(pady=15)
            
            if PLOTLY_AVAILABLE:
                # 优先使用 Plotly（支持交互式缩放和悬停详情）
                self.create_plotly_dashboard(right_frame, conn)
            elif ECHARTS_AVAILABLE:
                # 不关闭连接，传递给图表函数使用
                self.create_echarts_dashboard(right_frame, conn)
            else:
                self.create_matplotlib_dashboard(right_frame, conn)
        
        conn.close()
        
    def create_hd_stat_card(self, parent, title, value, icon, row, col):
        """创建高清统计卡片"""
        card = ttk.LabelFrame(parent, text="", padding="25")
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        
        parent.grid_rowconfigure(row, weight=1)
        parent.grid_columnconfigure(col, weight=1)
        
        ttk.Label(card, text=icon, font=('Segoe UI Emoji', 32)).pack(pady=10)
        ttk.Label(card, text=str(value), font=('Microsoft YaHei UI', 36, 'bold')).pack()
        ttk.Label(card, text=title, font=('Microsoft YaHei UI', 12)).pack(pady=5)

    def create_plotly_dashboard(self, parent, conn):
        """创建 Plotly 交互式图表仪表板（支持缩放和悬停详情）"""
        chart_frame = ttk.Frame(parent)
        chart_frame.pack(fill="both", expand=True)
        
        btn_frame = ttk.Frame(chart_frame)
        btn_frame.pack(fill="x", pady=10)
        
        ttk.Label(btn_frame, text="选择图表类型:", font=('Microsoft YaHei UI', 11)).pack(side="left", padx=10)
        
        def show_chart(chart_type):
            self.show_plotly_chart(chart_type)
        
        ttk.Button(btn_frame, text="🍰 掌握度分布", 
                  command=lambda: show_chart("pie")).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="📊 复习计划", 
                  command=lambda: show_chart("bar")).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="📈 学习趋势", 
                  command=lambda: show_chart("line")).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🎨 综合仪表盘", 
                  command=lambda: show_chart("dashboard"), style='Accent.TButton').pack(side="left", padx=5)
        
        self.chart_display_frame = ttk.Frame(chart_frame)
        self.chart_display_frame.pack(fill="both", expand=True, pady=10)
        
        info_text = """
        📊 Plotly 交互式数据可视化
        
        ✨ 特点：
        • 鼠标悬停显示详细数据
        • 滚轮缩放查看细节
        • 拖拽平移浏览数据
        • 一键导出为图片
        • 支持数据视图查看
        
        💡 使用方法：
        点击上方按钮生成交互式图表
        图表将在浏览器中打开
        """
        
        ttk.Label(self.chart_display_frame, text=info_text, font=('Microsoft YaHei UI', 11), 
                 justify="left").pack(pady=20)
    
    def show_plotly_chart(self, chart_type):
        """生成并显示 Plotly 交互式图表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if chart_type == "pie":
            self.create_plotly_pie_chart(cursor)
        elif chart_type == "bar":
            self.create_plotly_bar_chart(cursor)
        elif chart_type == "line":
            self.create_plotly_line_chart(cursor)
        elif chart_type == "dashboard":
            self.create_plotly_dashboard_all(cursor)
        
        conn.close()
    
    def create_plotly_pie_chart(self, cursor):
        """创建 Plotly 饼图 - 掌握度分布（交互式）"""
        cursor.execute("""
            SELECT mastery_level, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY mastery_level
        """, (self.current_user['id'],))
        mastery_data = cursor.fetchall()
        
        if not mastery_data:
            messagebox.showinfo("提示", "暂无数据")
            return
        
        mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
        labels = [mastery_names.get(level, '未知') for level, _ in mastery_data]
        values = [count for _, count in mastery_data]
        colors = ['#ff6b6b', '#4ecdc4', '#45b7d1']
        
        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            hole=0.4,
            marker_colors=colors[:len(labels)],
            textinfo='label+percent+value',
            textfont=dict(size=14, family='Microsoft YaHei'),
            hovertemplate='<b>%{label}</b><br>' +
                         '数量: %{value} 个<br>' +
                         '占比: %{percent}<br>' +
                         '<extra></extra>',
            pull=[0.05] * len(labels)
        )])
        
        fig.update_layout(
            title=dict(
                text='单词掌握度分布',
                font=dict(size=24, family='Microsoft YaHei'),
                x=0.5,
                xanchor='center'
            ),
            annotations=[dict(
                text=f'总计: {sum(values)} 个',
                x=0.5, y=0.5,
                font=dict(size=16, family='Microsoft YaHei'),
                showarrow=False
            )],
            showlegend=True,
            legend=dict(
                font=dict(size=12, family='Microsoft YaHei'),
                orientation='h',
                yanchor='bottom',
                y=-0.1,
                xanchor='center',
                x=0.5
            ),
            template='plotly_white'
        )
        
        html_path = "plotly_pie_chart.html"
        fig.write_html(html_path)
        webbrowser.open(os.path.abspath(html_path))
        messagebox.showinfo("成功", "交互式饼图已在浏览器中打开\n\n💡 提示：悬停查看详情，滚轮缩放")
    
    def create_plotly_bar_chart(self, cursor):
        """创建 Plotly 柱状图 - 复习计划（交互式）"""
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
            if i == 0:
                dates.append("今天")
            elif i == 1:
                dates.append("明天")
            else:
                dates.append(f"{date.month}/{date.day}")
            counts.append(count)
        
        fig = go.Figure(data=[go.Bar(
            x=dates,
            y=counts,
            marker=dict(
                color='#5470c6',
                line=dict(color='#3b5998', width=2),
                opacity=0.8
            ),
            text=counts,
            textposition='outside',
            textfont=dict(size=12, family='Microsoft YaHei', color='#333'),
            hovertemplate='<b>%{x}</b><br>' +
                         '复习单词数: %{y} 个<br>' +
                         '<extra></extra>'
        )])
        
        fig.update_layout(
            title=dict(
                text='未来7天复习计划',
                font=dict(size=24, family='Microsoft YaHei'),
                x=0.5
            ),
            xaxis=dict(
                title=dict(text='日期', font=dict(size=14, family='Microsoft YaHei')),
                tickfont=dict(size=12, family='Microsoft YaHei'),
                gridcolor='rgba(0,0,0,0.1)'
            ),
            yaxis=dict(
                title=dict(text='单词数', font=dict(size=14, family='Microsoft YaHei')),
                tickfont=dict(size=12, family='Microsoft YaHei'),
                gridcolor='rgba(0,0,0,0.1)',
                zerolinecolor='rgba(0,0,0,0.2)'
            ),
            template='plotly_white',
            bargap=0.3,
            autosize=True
        )
        
        fig.update_yaxes(range=[0, max(counts) * 1.2 if max(counts) > 0 else 5])
        
        html_path = "plotly_bar_chart.html"
        fig.write_html(html_path)
        webbrowser.open(os.path.abspath(html_path))
        messagebox.showinfo("成功", "交互式柱状图已在浏览器中打开\n\n💡 提示：悬停查看详情，滚轮缩放，拖拽平移")
    
    def create_plotly_line_chart(self, cursor):
        """创建 Plotly 折线图 - 学习趋势（交互式）"""
        cursor.execute("""
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM user_word_progress
            WHERE user_id=?
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 7
        """, (self.current_user['id'],))
        progress_data = cursor.fetchall()
        
        if not progress_data:
            messagebox.showinfo("提示", "暂无数据")
            return
        
        progress_data.reverse()
        dates = [datetime.strptime(d[0], '%Y-%m-%d').strftime('%m/%d') for d in progress_data]
        counts = [d[1] for d in progress_data]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=counts,
            mode='lines+markers+text',
            name='新增单词',
            line=dict(color='#5470c6', width=3),
            marker=dict(
                size=12,
                color='#91cc75',
                line=dict(color='#5470c6', width=2),
                symbol='circle'
            ),
            text=counts,
            textposition='top center',
            textfont=dict(size=12, family='Microsoft YaHei'),
            fill='tozeroy',
            fillcolor='rgba(84, 112, 198, 0.2)',
            hovertemplate='<b>日期: %{x}</b><br>' +
                         '新增单词: %{y} 个<br>' +
                         '<extra></extra>'
        ))
        
        fig.update_layout(
            title=dict(
                text='最近7天学习趋势',
                font=dict(size=24, family='Microsoft YaHei'),
                x=0.5
            ),
            xaxis=dict(
                title=dict(text='日期', font=dict(size=14, family='Microsoft YaHei')),
                tickfont=dict(size=12, family='Microsoft YaHei'),
                gridcolor='rgba(0,0,0,0.1)',
                showgrid=True
            ),
            yaxis=dict(
                title=dict(text='新增单词数', font=dict(size=14, family='Microsoft YaHei')),
                tickfont=dict(size=12, family='Microsoft YaHei'),
                gridcolor='rgba(0,0,0,0.1)',
                zerolinecolor='rgba(0,0,0,0.2)',
                showgrid=True
            ),
            template='plotly_white',
            showlegend=True,
            legend=dict(
                font=dict(size=12, family='Microsoft YaHei')
            )
        )
        
        fig.update_yaxes(range=[0, max(counts) * 1.3 if max(counts) > 0 else 5])
        
        html_path = "plotly_line_chart.html"
        fig.write_html(html_path)
        webbrowser.open(os.path.abspath(html_path))
        messagebox.showinfo("成功", "交互式折线图已在浏览器中打开\n\n💡 提示：悬停查看详情，滚轮缩放，拖拽平移")
    
    def create_plotly_dashboard_all(self, cursor):
        """创建 Plotly 综合仪表盘（2x2布局，多图表联动）"""
        fig = make_subplots(
            rows=2, cols=2,
            specs=[
                [{"type": "pie"}, {"type": "xy"}],
                [{"type": "xy"}, {"type": "table"}]
            ],
            subplot_titles=('掌握度分布', '未来7天复习计划', '最近7天学习趋势', '学习统计摘要'),
            horizontal_spacing=0.1,
            vertical_spacing=0.15
        )
        
        cursor.execute("""
            SELECT mastery_level, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY mastery_level
        """, (self.current_user['id'],))
        mastery_data = cursor.fetchall()
        
        if mastery_data:
            mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
            labels = [mastery_names.get(level, '未知') for level, _ in mastery_data]
            values = [count for _, count in mastery_data]
            colors = ['#ff6b6b', '#4ecdc4', '#45b7d1']
            
            fig.add_trace(go.Pie(
                labels=labels,
                values=values,
                hole=0.4,
                marker_colors=colors[:len(labels)],
                textinfo='label+percent',
                textfont=dict(size=11, family='Microsoft YaHei'),
                hovertemplate='<b>%{label}</b><br>数量: %{value} 个<br>占比: %{percent}<extra></extra>',
                showlegend=False
            ), row=1, col=1)
        
        today = datetime.now().date()
        dates_bar = []
        counts_bar = []
        
        for i in range(7):
            date = today + timedelta(days=i)
            cursor.execute("""
                SELECT COUNT(*) 
                FROM user_word_progress 
                WHERE user_id=? AND next_review_date=?
            """, (self.current_user['id'], date))
            count = cursor.fetchone()[0]
            if i == 0:
                dates_bar.append("今天")
            elif i == 1:
                dates_bar.append("明天")
            else:
                dates_bar.append(f"{date.month}/{date.day}")
            counts_bar.append(count)
        
        fig.add_trace(go.Bar(
            x=dates_bar,
            y=counts_bar,
            marker=dict(color='#5470c6', opacity=0.8),
            text=counts_bar,
            textposition='outside',
            hovertemplate='<b>%{x}</b><br>复习单词数: %{y} 个<extra></extra>',
            showlegend=False
        ), row=1, col=2)
        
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
            dates_line = [datetime.strptime(d[0], '%Y-%m-%d').strftime('%m/%d') for d in progress_data]
            counts_line = [d[1] for d in progress_data]
            
            fig.add_trace(go.Scatter(
                x=dates_line,
                y=counts_line,
                mode='lines+markers+text',
                line=dict(color='#5470c6', width=3),
                marker=dict(size=10, color='#91cc75', line=dict(color='#5470c6', width=2)),
                text=counts_line,
                textposition='top center',
                fill='tozeroy',
                fillcolor='rgba(84, 112, 198, 0.2)',
                hovertemplate='<b>日期: %{x}</b><br>新增单词: %{y} 个<extra></extra>',
                showlegend=False
            ), row=2, col=1)
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=?", (self.current_user['id'],))
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=? AND mastery_level=2", 
                      (self.current_user['id'],))
        mastered = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=? AND mastery_level=1", 
                      (self.current_user['id'],))
        learning = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=? AND mastery_level=0", 
                      (self.current_user['id'],))
        not_started = cursor.fetchone()[0]
        
        today_count = sum(counts_bar)
        mastery_rate = (mastered / total * 100) if total > 0 else 0
        
        table_data = [
            ['统计项', '数值'],
            ['总单词数', f'{total} 个'],
            ['已掌握', f'{mastered} 个'],
            ['学习中', f'{learning} 个'],
            ['未开始', f'{not_started} 个'],
            ['今日待复习', f'{today_count} 个'],
            ['掌握率', f'{mastery_rate:.1f}%']
        ]
        
        fig.add_trace(go.Table(
            header=dict(
                values=table_data[0],
                fill_color='#5470c6',
                font=dict(color='white', size=13, family='Microsoft YaHei'),
                align='center',
                height=35
            ),
            cells=dict(
                values=[list(row) for row in zip(*table_data[1:])],
                fill_color=[['#f8f9fa', '#ffffff'] * 10],
                font=dict(size=12, family='Microsoft YaHei'),
                align=['left', 'center'],
                height=30
            )
        ), row=2, col=2)
        
        fig.update_layout(
            title=dict(
                text='📚 学习数据分析仪表盘',
                font=dict(size=28, family='Microsoft YaHei', color='#333'),
                x=0.5,
                y=0.98
            ),
            template='plotly_white',
            height=800,
            showlegend=False
        )
        
        fig.update_xaxes(
            tickfont=dict(family='Microsoft YaHei', size=10),
            gridcolor='rgba(0,0,0,0.05)'
        )
        fig.update_yaxes(
            tickfont=dict(family='Microsoft YaHei', size=10),
            gridcolor='rgba(0,0,0,0.05)'
        )
        
        for annotation in fig['layout']['annotations']:
            annotation['font'] = dict(size=14, family='Microsoft YaHei', color='#555')
        
        html_path = "plotly_dashboard.html"
        fig.write_html(html_path)
        webbrowser.open(os.path.abspath(html_path))
        messagebox.showinfo("成功", "综合仪表盘已在浏览器中打开\n\n💡 功能：\n• 悬停查看各图表详情\n• 滚轮缩放查看细节\n• 工具栏支持导出图片")

    def create_echarts_dashboard(self, parent, cursor):
        """创建嵌入式图表仪表板"""
        # 创建图表容器
        chart_frame = ttk.Frame(parent)
        chart_frame.pack(fill="both", expand=True)
        
        # 创建按钮框架
        btn_frame = ttk.Frame(chart_frame)
        btn_frame.pack(fill="x", pady=10)
        
        ttk.Label(btn_frame, text="选择图表类型:", font=('Microsoft YaHei UI', 11)).pack(side="left", padx=10)
        
        # 在应用内显示图表
        def show_chart(chart_type):
            self.show_embedded_chart(chart_type)
        
        ttk.Button(btn_frame, text="📊 掌握度分布", 
                  command=lambda: show_chart("pie")).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="📈 复习计划", 
                  command=lambda: show_chart("bar")).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="📉 学习趋势", 
                  command=lambda: show_chart("line")).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="🎨 查看所有图表", 
                  command=lambda: show_chart("all"), style='Accent.TButton').pack(side="left", padx=5)
        
        # 图表显示区域
        self.chart_display_frame = ttk.Frame(chart_frame)
        self.chart_display_frame.pack(fill="both", expand=True, pady=10)
        
        # 默认显示提示信息
        info_text = """
        📊 高清数据可视化
        
        ✨ 特点：
        • 高清矢量图表
        • 应用内直接显示
        • 实时数据更新
        • 多种图表类型
        
        💡 使用方法：
        点击上方按钮查看不同类型的图表
        """
        
        ttk.Label(self.chart_display_frame, text=info_text, font=('Microsoft YaHei UI', 11), 
                 justify="left").pack(pady=20)
    
    def show_embedded_chart(self, chart_type):
        """在应用内显示图表"""
        # 清空当前显示区域
        for widget in self.chart_display_frame.winfo_children():
            widget.destroy()
        
        if not MATPLOTLIB_AVAILABLE:
            ttk.Label(self.chart_display_frame, 
                     text="❌ 未安装 matplotlib\n请运行: pip install matplotlib",
                     font=('Microsoft YaHei UI', 12)).pack(pady=50)
            return
        
        # 获取数据
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建图表
        if chart_type == "all":
            self.show_all_charts_embedded(cursor)
        else:
            # 创建单个图表
            fig = Figure(figsize=(10, 6), dpi=100, facecolor='white')
            
            if chart_type == "pie":
                self.create_pie_chart_embedded(fig, cursor)
            elif chart_type == "bar":
                self.create_bar_chart_embedded(fig, cursor)
            elif chart_type == "line":
                self.create_line_chart_embedded(fig, cursor)
            
            # 嵌入到 Tkinter
            canvas = FigureCanvasTkAgg(fig, master=self.chart_display_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True)
        
        conn.close()
    
    def create_pie_chart_embedded(self, fig, cursor):
        """创建嵌入式饼图 - 掌握度分布"""
        cursor.execute("""
            SELECT mastery_level, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY mastery_level
        """, (self.current_user['id'],))
        mastery_data = cursor.fetchall()
        
        if not mastery_data:
            ax = fig.add_subplot(111)
            ax.text(0.5, 0.5, '暂无数据', ha='center', va='center', fontsize=16)
            ax.axis('off')
            return
        
        mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
        labels = [mastery_names.get(level, '未知') for level, _ in mastery_data]
        sizes = [count for _, count in mastery_data]
        colors = ['#ff9999', '#66b3ff', '#99ff99']
        
        ax = fig.add_subplot(111)
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors[:len(sizes)], 
                                           autopct='%1.1f%%', startangle=90,
                                           textprops={'fontsize': 12})
        
        # 设置百分比文字样式
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(11)
        
        ax.set_title(f'单词掌握度分布 (总计: {sum(sizes)} 个)', fontsize=16, pad=20, fontweight='bold')
        ax.axis('equal')
    
    def create_bar_chart_embedded(self, fig, cursor):
        """创建嵌入式柱状图 - 复习计划"""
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
        
        ax = fig.add_subplot(111)
        bars = ax.bar(dates, counts, color='#5470c6', alpha=0.8, edgecolor='#3b5998', linewidth=1.5)
        
        # 在柱子上显示数值
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}',
                       ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        ax.set_xlabel('日期', fontsize=12, fontweight='bold')
        ax.set_ylabel('单词数', fontsize=12, fontweight='bold')
        ax.set_title('未来7天复习计划', fontsize=16, pad=20, fontweight='bold')
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        # 设置背景色
        ax.set_facecolor('#f8f9fa')
        fig.patch.set_facecolor('white')
    
    def create_line_chart_embedded(self, fig, cursor):
        """创建嵌入式折线图 - 学习趋势"""
        cursor.execute("""
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM user_word_progress
            WHERE user_id=?
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 7
        """, (self.current_user['id'],))
        progress_data = cursor.fetchall()
        
        if not progress_data:
            ax = fig.add_subplot(111)
            ax.text(0.5, 0.5, '暂无数据', ha='center', va='center', fontsize=16)
            ax.axis('off')
            return
        
        progress_data.reverse()
        dates = [datetime.strptime(d[0], '%Y-%m-%d').strftime('%m/%d') for d in progress_data]
        counts = [d[1] for d in progress_data]
        
        ax = fig.add_subplot(111)
        line = ax.plot(dates, counts, marker='o', linewidth=2.5, markersize=8, 
                      color='#5470c6', markerfacecolor='#91cc75', markeredgecolor='#5470c6',
                      markeredgewidth=2)
        
        # 填充区域
        ax.fill_between(range(len(dates)), counts, alpha=0.3, color='#5470c6')
        
        # 在点上显示数值
        for i, (x, y) in enumerate(zip(range(len(dates)), counts)):
            ax.text(x, y + max(counts)*0.05, str(y), ha='center', va='bottom', 
                   fontsize=10, fontweight='bold')
        
        ax.set_xlabel('日期', fontsize=12, fontweight='bold')
        ax.set_ylabel('新增单词数', fontsize=12, fontweight='bold')
        ax.set_title('最近7天学习趋势', fontsize=16, pad=20, fontweight='bold')
        ax.set_xticks(range(len(dates)))
        ax.set_xticklabels(dates)
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        
        # 设置背景色
        ax.set_facecolor('#f8f9fa')
        fig.patch.set_facecolor('white')
    
    def show_all_charts_embedded(self, cursor):
        """显示所有图表（2x2布局）"""
        fig = Figure(figsize=(14, 10), dpi=100, facecolor='white')
        
        # 饼图
        ax1 = fig.add_subplot(2, 2, 1)
        cursor.execute("""
            SELECT mastery_level, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY mastery_level
        """, (self.current_user['id'],))
        mastery_data = cursor.fetchall()
        
        if mastery_data:
            mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
            labels = [mastery_names.get(level, '未知') for level, _ in mastery_data]
            sizes = [count for _, count in mastery_data]
            colors = ['#ff9999', '#66b3ff', '#99ff99']
            ax1.pie(sizes, labels=labels, colors=colors[:len(sizes)], autopct='%1.1f%%', startangle=90)
            ax1.set_title('掌握度分布', fontsize=14, fontweight='bold', pad=10)
        
        # 柱状图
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
        
        ax2.bar(dates, counts, color='#5470c6', alpha=0.8)
        ax2.set_title('未来7天复习计划', fontsize=14, fontweight='bold', pad=10)
        ax2.set_ylabel('单词数', fontsize=10)
        ax2.grid(axis='y', alpha=0.3)
        
        # 折线图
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
            dates_line = [datetime.strptime(d[0], '%Y-%m-%d').strftime('%m/%d') for d in progress_data]
            counts_line = [d[1] for d in progress_data]
            ax3.plot(dates_line, counts_line, marker='o', linewidth=2, markersize=6, color='#5470c6')
            ax3.fill_between(range(len(dates_line)), counts_line, alpha=0.3, color='#5470c6')
            ax3.set_title('学习趋势', fontsize=14, fontweight='bold', pad=10)
            ax3.set_ylabel('新增单词数', fontsize=10)
            ax3.grid(True, alpha=0.3)
        
        # 统计信息
        ax4 = fig.add_subplot(2, 2, 4)
        ax4.axis('off')
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=?", (self.current_user['id'],))
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=? AND mastery_level=2", 
                      (self.current_user['id'],))
        mastered = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM user_word_progress WHERE user_id=? AND mastery_level=1", 
                      (self.current_user['id'],))
        learning = cursor.fetchone()[0]
        
        stats_text = f"""
        📊 学习统计
        
        总单词数: {total}
        已掌握: {mastered}
        学习中: {learning}
        掌握率: {(mastered/total*100 if total > 0 else 0):.1f}%
        
        💪 继续加油！
        """
        
        ax4.text(0.5, 0.5, stats_text, ha='center', va='center', 
                fontsize=13, family='Microsoft YaHei UI',
                bbox=dict(boxstyle='round', facecolor='#e8f4f8', alpha=0.8, pad=1))
        
        fig.tight_layout(pad=2.0)
        
        # 嵌入到 Tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.chart_display_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def create_pie_chart(self):
        """创建饼图 - 掌握度分布"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT mastery_level, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY mastery_level
        """, (self.current_user['id'],))
        mastery_data = cursor.fetchall()
        conn.close()
        
        if not mastery_data:
            messagebox.showinfo("提示", "暂无数据")
            return
        
        mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
        data = [(mastery_names.get(level, '未知'), count) for level, count in mastery_data]
        
        pie = (
            Pie(init_opts=opts.InitOpts(theme=ThemeType.MACARONS, width="1200px", height="600px"))
            .add(
                "掌握度",
                data,
                radius=["40%", "70%"],
                label_opts=opts.LabelOpts(
                    formatter="{b}: {c} ({d}%)",
                    font_size=14,
                    font_family="Microsoft YaHei"
                ),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="单词掌握度分布",
                    subtitle=f"总计: {sum([d[1] for d in data])} 个单词",
                    title_textstyle_opts=opts.TextStyleOpts(font_size=24, font_family="Microsoft YaHei"),
                    subtitle_textstyle_opts=opts.TextStyleOpts(font_size=16, font_family="Microsoft YaHei")
                ),
                legend_opts=opts.LegendOpts(
                    orient="vertical",
                    pos_top="15%",
                    pos_left="2%",
                    textstyle_opts=opts.TextStyleOpts(font_size=14, font_family="Microsoft YaHei")
                ),
                toolbox_opts=opts.ToolboxOpts(
                    feature=opts.ToolBoxFeatureOpts(
                        save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(title="保存为图片"),
                        restore=opts.ToolBoxFeatureRestoreOpts(title="还原"),
                        data_view=opts.ToolBoxFeatureDataViewOpts(title="数据视图"),
                    )
                ),
            )
            .set_series_opts(
                tooltip_opts=opts.TooltipOpts(trigger="item", formatter="{b}: {c} ({d}%)"),
            )
        )
        
        html_path = "chart_pie.html"
        pie.render(html_path)
        webbrowser.open(os.path.abspath(html_path))
    
    def create_bar_chart(self):
        """创建柱状图 - 未来7天复习计划"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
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
        
        conn.close()
        
        bar = (
            Bar(init_opts=opts.InitOpts(theme=ThemeType.MACARONS, width="1200px", height="600px"))
            .add_xaxis(dates)
            .add_yaxis(
                "复习单词数",
                counts,
                label_opts=opts.LabelOpts(
                    is_show=True,
                    position="top",
                    font_size=12,
                    font_family="Microsoft YaHei"
                ),
                itemstyle_opts=opts.ItemStyleOpts(
                    color="#5470c6",
                    border_radius=[10, 10, 0, 0]
                ),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="未来7天复习计划",
                    subtitle="合理安排学习时间",
                    title_textstyle_opts=opts.TextStyleOpts(font_size=24, font_family="Microsoft YaHei"),
                    subtitle_textstyle_opts=opts.TextStyleOpts(font_size=16, font_family="Microsoft YaHei")
                ),
                xaxis_opts=opts.AxisOpts(
                    name="日期",
                    axislabel_opts=opts.LabelOpts(font_size=12, font_family="Microsoft YaHei")
                ),
                yaxis_opts=opts.AxisOpts(
                    name="单词数",
                    axislabel_opts=opts.LabelOpts(font_size=12, font_family="Microsoft YaHei")
                ),
                toolbox_opts=opts.ToolboxOpts(
                    feature=opts.ToolBoxFeatureOpts(
                        save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(title="保存为图片"),
                        restore=opts.ToolBoxFeatureRestoreOpts(title="还原"),
                        data_view=opts.ToolBoxFeatureDataViewOpts(title="数据视图"),
                    )
                ),
            )
        )
        
        html_path = "chart_bar.html"
        bar.render(html_path)
        webbrowser.open(os.path.abspath(html_path))
    
    def create_line_chart(self):
        """创建折线图 - 学习趋势"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DATE(created_at) as date, COUNT(*) as count
            FROM user_word_progress
            WHERE user_id=?
            GROUP BY DATE(created_at)
            ORDER BY date DESC
            LIMIT 7
        """, (self.current_user['id'],))
        progress_data = cursor.fetchall()
        conn.close()
        
        if not progress_data:
            messagebox.showinfo("提示", "暂无数据")
            return
        
        progress_data.reverse()
        dates = [datetime.strptime(d[0], '%Y-%m-%d').strftime('%m/%d') for d in progress_data]
        counts = [d[1] for d in progress_data]
        
        line = (
            Line(init_opts=opts.InitOpts(theme=ThemeType.MACARONS, width="1200px", height="600px"))
            .add_xaxis(dates)
            .add_yaxis(
                "新增单词",
                counts,
                is_smooth=True,
                label_opts=opts.LabelOpts(
                    is_show=True,
                    font_size=12,
                    font_family="Microsoft YaHei"
                ),
                linestyle_opts=opts.LineStyleOpts(width=3),
                itemstyle_opts=opts.ItemStyleOpts(
                    color="#91cc75",
                    border_color="#fff",
                    border_width=2
                ),
                areastyle_opts=opts.AreaStyleOpts(opacity=0.3),
            )
            .set_global_opts(
                title_opts=opts.TitleOpts(
                    title="最近7天学习趋势",
                    subtitle="持续学习，稳步提升",
                    title_textstyle_opts=opts.TextStyleOpts(font_size=24, font_family="Microsoft YaHei"),
                    subtitle_textstyle_opts=opts.TextStyleOpts(font_size=16, font_family="Microsoft YaHei")
                ),
                xaxis_opts=opts.AxisOpts(
                    name="日期",
                    axislabel_opts=opts.LabelOpts(font_size=12, font_family="Microsoft YaHei")
                ),
                yaxis_opts=opts.AxisOpts(
                    name="新增数",
                    axislabel_opts=opts.LabelOpts(font_size=12, font_family="Microsoft YaHei")
                ),
                toolbox_opts=opts.ToolboxOpts(
                    feature=opts.ToolBoxFeatureOpts(
                        save_as_image=opts.ToolBoxFeatureSaveAsImageOpts(title="保存为图片"),
                        restore=opts.ToolBoxFeatureRestoreOpts(title="还原"),
                        data_view=opts.ToolBoxFeatureDataViewOpts(title="数据视图"),
                        data_zoom=opts.ToolBoxFeatureDataZoomOpts(title="区域缩放"),
                    )
                ),
            )
        )
        
        html_path = "chart_line.html"
        line.render(html_path)
        webbrowser.open(os.path.abspath(html_path))
    
    def create_all_charts(self):
        """创建综合仪表盘"""
        from pyecharts.charts import Page
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        page = Page(layout=Page.SimplePageLayout)
        
        # 添加所有图表
        # 饼图
        cursor.execute("""
            SELECT mastery_level, COUNT(*) 
            FROM user_word_progress 
            WHERE user_id=? 
            GROUP BY mastery_level
        """, (self.current_user['id'],))
        mastery_data = cursor.fetchall()
        
        if mastery_data:
            mastery_names = {0: '未学', 1: '学习中', 2: '已掌握'}
            data = [(mastery_names.get(level, '未知'), count) for level, count in mastery_data]
            
            pie = (
                Pie(init_opts=opts.InitOpts(theme=ThemeType.MACARONS, width="1400px", height="500px"))
                .add("", data, radius=["40%", "70%"])
                .set_global_opts(title_opts=opts.TitleOpts(title="掌握度分布"))
            )
            page.add(pie)
        
        # 柱状图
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
        
        conn.close()
        
        bar = (
            Bar(init_opts=opts.InitOpts(theme=ThemeType.MACARONS, width="1400px", height="500px"))
            .add_xaxis(dates)
            .add_yaxis("复习单词数", counts)
            .set_global_opts(title_opts=opts.TitleOpts(title="未来7天复习计划"))
        )
        page.add(bar)
        
        # 折线图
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
            
            line = (
                Line(init_opts=opts.InitOpts(theme=ThemeType.MACARONS, width="1400px", height="500px"))
                .add_xaxis(dates)
                .add_yaxis("新增单词", counts, is_smooth=True, areastyle_opts=opts.AreaStyleOpts(opacity=0.3))
                .set_global_opts(title_opts=opts.TitleOpts(title="学习趋势"))
            )
            page.add(line)
        
        conn.close()
        
        html_path = "dashboard.html"
        page.render(html_path)
        webbrowser.open(os.path.abspath(html_path))

    def create_matplotlib_dashboard(self, parent, conn):
        """备用：使用 matplotlib 创建图表"""
        cursor = conn.cursor()
        fig = Figure(figsize=(10, 8), dpi=100)
        
        # 图表1：掌握度分布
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
            ax1.set_title('掌握度分布', fontsize=14, fontweight='bold')
        
        # 图表2：未来7天复习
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
        ax2.set_title('未来7天复习计划', fontsize=14, fontweight='bold')
        ax2.set_xlabel('日期')
        ax2.set_ylabel('单词数')
        ax2.tick_params(axis='x', rotation=45)
        
        fig.tight_layout()
        
        canvas = FigureCanvasTkAgg(fig, parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
    
    # ==================== 单词管理（高清版） ====================
    
    def show_word_list(self):
        """显示单词列表"""
        self.clear_window()
        
        # 顶部导航
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=20, pady=10)
        
        ttk.Button(nav_frame, text="← 返回仪表盘", command=self.show_dashboard).pack(side="left")
        ttk.Button(nav_frame, text="➕ 添加单词", command=self.show_add_word, 
                  style='Accent.TButton').pack(side="right", padx=5)
        
        # 主内容
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        # 标题和搜索
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill="x", pady=10)
        
        ttk.Label(header_frame, text="我的单词本", style='Subtitle.TLabel').pack(side="left")
        
        # 搜索框
        search_frame = ttk.Frame(header_frame)
        search_frame.pack(side="right")
        
        ttk.Label(search_frame, text="🔍 搜索:", font=('Microsoft YaHei UI', 11)).pack(side="left", padx=5)
        search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=search_var, width=25, 
                                font=('Microsoft YaHei UI', 11))
        search_entry.pack(side="left")
        
        # 单词列表
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill="both", expand=True, pady=15)
        
        v_scrollbar = ttk.Scrollbar(tree_frame)
        v_scrollbar.pack(side="right", fill="y")
        
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        columns = ("单词", "音标", "释义", "例句", "标签", "掌握度", "下次复习")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", 
                           yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set,
                           height=20)
        v_scrollbar.config(command=tree.yview)
        h_scrollbar.config(command=tree.xview)
        
        # 设置列
        for col in columns:
            tree.heading(col, text=col)
        
        tree.column("单词", width=120)
        tree.column("音标", width=120)
        tree.column("释义", width=250)
        tree.column("例句", width=250)
        tree.column("标签", width=120)
        tree.column("掌握度", width=100)
        tree.column("下次复习", width=120)
        
        # 设置行高
        style = ttk.Style()
        style.configure("Treeview", rowheight=30, font=('Microsoft YaHei UI', 10))
        style.configure("Treeview.Heading", font=('Microsoft YaHei UI', 11, 'bold'))
        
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
                
                def truncate(text, length=40):
                    if not text:
                        return ""
                    return text[:length] + "..." if len(text) > length else text
                
                tree.insert("", "end", values=(
                    word,
                    phonetic or "",
                    truncate(definition, 40),
                    truncate(example, 40),
                    tags or "",
                    mastery_text,
                    next_date or ""
                ), tags=(word_id,))
            
            conn.close()
        
        load_data()
        
        search_var.trace('w', lambda *args: load_data(search_var.get()))
        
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
        btn_frame.pack(pady=15)
        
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
        nav_frame.pack(fill="x", padx=20, pady=10)
        ttk.Button(nav_frame, text="← 返回单词列表", command=self.show_word_list).pack(side="left")
        
        main_frame = ttk.Frame(self.root, padding="40")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="添加新单词", style='Subtitle.TLabel').pack(pady=15)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=30)
        
        ttk.Label(form_frame, text="单词:", font=('Microsoft YaHei UI', 11)).grid(row=0, column=0, sticky="e", padx=10, pady=10)
        word_entry = ttk.Entry(form_frame, width=45, font=('Microsoft YaHei UI', 11))
        word_entry.grid(row=0, column=1, padx=10, pady=10)
        
        if TTS_AVAILABLE:
            ttk.Button(form_frame, text="🔊", width=4,
                      command=lambda: self.speak(word_entry.get())).grid(row=0, column=2, padx=5)
        
        ttk.Label(form_frame, text="音标:", font=('Microsoft YaHei UI', 11)).grid(row=1, column=0, sticky="e", padx=10, pady=10)
        phonetic_entry = ttk.Entry(form_frame, width=45, font=('Microsoft YaHei UI', 11))
        phonetic_entry.grid(row=1, column=1, padx=10, pady=10)
        
        ttk.Label(form_frame, text="释义:", font=('Microsoft YaHei UI', 11)).grid(row=2, column=0, sticky="ne", padx=10, pady=10)
        definition_text = scrolledtext.ScrolledText(form_frame, width=35, height=5, font=('Microsoft YaHei UI', 11))
        definition_text.grid(row=2, column=1, padx=10, pady=10)
        
        ttk.Label(form_frame, text="例句:", font=('Microsoft YaHei UI', 11)).grid(row=3, column=0, sticky="ne", padx=10, pady=10)
        example_text = scrolledtext.ScrolledText(form_frame, width=35, height=5, font=('Microsoft YaHei UI', 11))
        example_text.grid(row=3, column=1, padx=10, pady=10)
        
        ttk.Label(form_frame, text="标签:", font=('Microsoft YaHei UI', 11)).grid(row=4, column=0, sticky="e", padx=10, pady=10)
        tags_entry = ttk.Entry(form_frame, width=45, font=('Microsoft YaHei UI', 11))
        tags_entry.grid(row=4, column=1, padx=10, pady=10)
        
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
        
        ttk.Button(form_frame, text="💾 保存", command=save_word, width=20, 
                  style='Accent.TButton').grid(row=5, column=1, pady=30)
    
    def show_edit_word(self, word_id):
        """编辑单词"""
        self.clear_window()
        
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
        
        nav_frame = ttk.Frame(self.root)
        nav_frame.pack(fill="x", padx=20, pady=10)
        ttk.Button(nav_frame, text="← 返回单词列表", command=self.show_word_list).pack(side="left")
        
        main_frame = ttk.Frame(self.root, padding="40")
        main_frame.pack(fill="both", expand=True)
        
        ttk.Label(main_frame, text="编辑单词", style='Subtitle.TLabel').pack(pady=15)
        
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(pady=30)
        
        ttk.Label(form_frame, text="单词:", font=('Microsoft YaHei UI', 11)).grid(row=0, column=0, sticky="e", padx=10, pady=10)
        word_entry = ttk.Entry(form_frame, width=45, font=('Microsoft YaHei UI', 11))
        word_entry.insert(0, word)
        word_entry.grid(row=0, column=1, padx=10, pady=10)
        
        if TTS_AVAILABLE:
            ttk.Button(form_frame, text="🔊", width=4,
                      command=lambda: self.speak(word_entry.get())).grid(row=0, column=2, padx=5)
        
        ttk.Label(form_frame, text="音标:", font=('Microsoft YaHei UI', 11)).grid(row=1, column=0, sticky="e", padx=10, pady=10)
        phonetic_entry = ttk.Entry(form_frame, width=45, font=('Microsoft YaHei UI', 11))
        phonetic_entry.insert(0, phonetic or "")
        phonetic_entry.grid(row=1, column=1, padx=10, pady=10)
        
        ttk.Label(form_frame, text="释义:", font=('Microsoft YaHei UI', 11)).grid(row=2, column=0, sticky="ne", padx=10, pady=10)
        definition_text = scrolledtext.ScrolledText(form_frame, width=35, height=5, font=('Microsoft YaHei UI', 11))
        definition_text.insert("1.0", definition or "")
        definition_text.grid(row=2, column=1, padx=10, pady=10)
        
        ttk.Label(form_frame, text="例句:", font=('Microsoft YaHei UI', 11)).grid(row=3, column=0, sticky="ne", padx=10, pady=10)
        example_text = scrolledtext.ScrolledText(form_frame, width=35, height=5, font=('Microsoft YaHei UI', 11))
        example_text.insert("1.0", example or "")
        example_text.grid(row=3, column=1, padx=10, pady=10)
        
        ttk.Label(form_frame, text="标签:", font=('Microsoft YaHei UI', 11)).grid(row=4, column=0, sticky="e", padx=10, pady=10)
        tags_entry = ttk.Entry(form_frame, width=45, font=('Microsoft YaHei UI', 11))
        tags_entry.insert(0, tags or "")
        tags_entry.grid(row=4, column=1, padx=10, pady=10)
        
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
        btn_frame.grid(row=5, column=1, pady=30)
        
        ttk.Button(btn_frame, text="💾 保存修改", command=update_word, width=15, 
                  style='Accent.TButton').pack(side="left", padx=5)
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
        nav_frame.pack(fill="x", padx=20, pady=10)
        
        progress_text = f"进度: {self.current_review_index + 1}/{len(self.review_words)}"
        ttk.Label(nav_frame, text=progress_text, font=('Microsoft YaHei UI', 12)).pack(side="left")
        ttk.Button(nav_frame, text="退出复习", command=self.show_dashboard).pack(side="right")
        
        card_frame = ttk.Frame(self.root, padding="60")
        card_frame.pack(expand=True)
        
        word_frame = ttk.Frame(card_frame)
        word_frame.pack(pady=30)
        
        ttk.Label(word_frame, text=word, font=('Microsoft YaHei UI', 42, 'bold')).pack(side="left", padx=15)
        
        if TTS_AVAILABLE:
            ttk.Button(word_frame, text="🔊 朗读", 
                      command=lambda: self.speak(word)).pack(side="left")
        
        if phonetic:
            ttk.Label(card_frame, text=f"[{phonetic}]", font=('Microsoft YaHei UI', 16)).pack()
        
        answer_frame = ttk.Frame(card_frame)
        answer_frame.pack(pady=30)
        answer_frame.pack_forget()
        
        ttk.Label(answer_frame, text="释义:", font=('Microsoft YaHei UI', 14, 'bold')).pack(anchor="w")
        ttk.Label(answer_frame, text=definition, wraplength=600, justify="left", 
                 font=('Microsoft YaHei UI', 12)).pack(anchor="w", pady=10)
        
        if example:
            ttk.Label(answer_frame, text="例句:", font=('Microsoft YaHei UI', 14, 'bold')).pack(anchor="w", pady=(15, 0))
            ttk.Label(answer_frame, text=example, wraplength=600, justify="left", 
                     font=('Microsoft YaHei UI', 12), foreground="gray").pack(anchor="w")
        
        btn_frame = ttk.Frame(card_frame)
        btn_frame.pack(pady=40)
        
        show_btn = ttk.Button(btn_frame, text="显示答案", width=20, style='Accent.TButton')
        show_btn.pack()
        
        result_frame = ttk.Frame(btn_frame)
        
        def show_answer():
            answer_frame.pack(pady=30)
            show_btn.pack_forget()
            result_frame.pack(pady=15)
        
        def submit_result(remembered):
            self.update_progress(progress_id, repetition, remembered)
            self.current_review_index += 1
            self.show_review_card()
        
        show_btn.config(command=show_answer)
        
        ttk.Button(result_frame, text="✅ 记得", command=lambda: submit_result(True), 
                  width=15, style='Accent.TButton').pack(side="left", padx=10)
        ttk.Button(result_frame, text="❌ 忘了", command=lambda: submit_result(False), 
                  width=15).pack(side="left", padx=10)
        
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
    # 设置控制台编码
    import sys
    import io
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    print("\n" + "="*70)
    print("  英语词汇学习系统 - 高清版")
    print("  高 DPI 支持 | Plotly 交互式图表 | 优美界面")
    print("="*70)
    
    if PLOTLY_AVAILABLE:
        print("\n  ✅ Plotly 已安装 - 支持交互式缩放和悬停详情")
        print("  💡 图表将在浏览器中打开，支持：")
        print("     • 鼠标悬停查看详细数据")
        print("     • 滚轮缩放查看细节")
        print("     • 拖拽平移浏览数据")
        print("     • 一键导出为图片")
    else:
        print("\n  提示：未安装 plotly，将尝试使用 pyecharts")
        print("  安装命令: pip install plotly")
        print("  Plotly 提供更好的交互式体验，强烈推荐安装！")
        
        if not ECHARTS_AVAILABLE:
            print("\n  提示：未安装 pyecharts，将使用 matplotlib 备用方案")
            print("  安装命令: pip install pyecharts")
    
    if not PLOTLY_AVAILABLE and not ECHARTS_AVAILABLE and not MATPLOTLIB_AVAILABLE:
        print("\n  警告：未安装任何图表库，图表功能不可用")
        print("  安装命令: pip install plotly pyecharts matplotlib")
    
    if not TTS_AVAILABLE:
        print("\n  提示：未安装 pyttsx3，语音功能不可用")
        print("  安装命令: pip install pyttsx3")
    
    print("\n" + "="*70 + "\n")
    
    app = VocabularyApp()
    app.run()
