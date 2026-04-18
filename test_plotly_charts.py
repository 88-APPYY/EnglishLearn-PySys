# -*- coding: utf-8 -*-
"""测试 Plotly 图表生成"""
import sqlite3
import os
from datetime import datetime, timedelta

print("=" * 60)
print("Test Plotly Interactive Charts")
print("=" * 60)

try:
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    print("[OK] Plotly imported successfully")
except ImportError as e:
    print(f"[ERROR] Plotly import failed: {e}")
    print("Please run: pip install plotly")
    exit(1)

db_path = 'vocabulary.db'

def test_plotly_pie():
    """测试饼图生成"""
    print("\n[Test] Pie Chart...")
    
    if not os.path.exists(db_path):
        print("  [Warning] Database not found, using mock data")
        labels = ['Not Started', 'Learning', 'Mastered']
        values = [5, 15, 10]
    else:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM users LIMIT 1")
        user_result = cursor.fetchone()
        if not user_result:
            print("  [Warning] No user data, using mock data")
            labels = ['Not Started', 'Learning', 'Mastered']
            values = [5, 15, 10]
        else:
            user_id = user_result[0]
            cursor.execute("""
                SELECT mastery_level, COUNT(*) 
                FROM user_word_progress 
                WHERE user_id=? 
                GROUP BY mastery_level
            """, (user_id,))
            mastery_data = cursor.fetchall()
            
            if not mastery_data:
                print("  [Warning] No word data, using mock data")
                labels = ['Not Started', 'Learning', 'Mastered']
                values = [5, 15, 10]
            else:
                mastery_names = {0: 'Not Started', 1: 'Learning', 2: 'Mastered'}
                labels = [mastery_names.get(level, 'Unknown') for level, _ in mastery_data]
                values = [count for _, count in mastery_data]
        
        conn.close()
    
    colors = ['#ff6b6b', '#4ecdc4', '#45b7d1']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        marker_colors=colors[:len(labels)],
        textinfo='label+percent+value',
        textfont=dict(size=14),
        hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<br><extra></extra>',
        pull=[0.05] * len(labels)
    )])
    
    fig.update_layout(
        title=dict(
            text='Word Mastery Distribution',
            font=dict(size=24),
            x=0.5
        ),
        annotations=[dict(
            text=f'Total: {sum(values)} words',
            x=0.5, y=0.5,
            font=dict(size=16),
            showarrow=False
        )],
        template='plotly_white'
    )
    
    html_path = "test_plotly_pie.html"
    fig.write_html(html_path)
    print(f"  [OK] Pie chart created: {html_path}")
    return True

def test_plotly_bar():
    """测试柱状图生成"""
    print("\n[Test] Bar Chart...")
    
    today = datetime.now().date()
    dates = []
    counts = [3, 5, 2, 7, 4, 6, 3]
    
    for i in range(7):
        date = today + timedelta(days=i)
        if i == 0:
            dates.append("Today")
        elif i == 1:
            dates.append("Tomorrow")
        else:
            dates.append(f"{date.month}/{date.day}")
    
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
        hovertemplate='<b>%{x}</b><br>Words to review: %{y}<br><extra></extra>'
    )])
    
    fig.update_layout(
        title=dict(
            text='7-Day Review Plan',
            font=dict(size=24),
            x=0.5
        ),
        xaxis=dict(title='Date'),
        yaxis=dict(title='Word Count'),
        template='plotly_white'
    )
    
    html_path = "test_plotly_bar.html"
    fig.write_html(html_path)
    print(f"  [OK] Bar chart created: {html_path}")
    return True

def test_plotly_line():
    """测试折线图生成"""
    print("\n[Test] Line Chart...")
    
    dates = ['04/12', '04/13', '04/14', '04/15', '04/16', '04/17', '04/18']
    counts = [5, 8, 3, 10, 6, 12, 7]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=counts,
        mode='lines+markers+text',
        name='New Words',
        line=dict(color='#5470c6', width=3),
        marker=dict(
            size=12,
            color='#91cc75',
            line=dict(color='#5470c6', width=2)
        ),
        text=counts,
        textposition='top center',
        fill='tozeroy',
        fillcolor='rgba(84, 112, 198, 0.2)',
        hovertemplate='<b>Date: %{x}</b><br>New Words: %{y}<br><extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text='7-Day Learning Trend',
            font=dict(size=24),
            x=0.5
        ),
        xaxis=dict(title='Date'),
        yaxis=dict(title='New Words'),
        template='plotly_white'
    )
    
    html_path = "test_plotly_line.html"
    fig.write_html(html_path)
    print(f"  [OK] Line chart created: {html_path}")
    return True

def test_plotly_dashboard():
    """测试综合仪表盘生成"""
    print("\n[Test] Dashboard...")
    
    fig = make_subplots(
        rows=2, cols=2,
        specs=[
            [{"type": "pie"}, {"type": "xy"}],
            [{"type": "xy"}, {"type": "table"}]
        ],
        subplot_titles=('Mastery Distribution', '7-Day Review Plan', '7-Day Learning Trend', 'Statistics Summary'),
        horizontal_spacing=0.1,
        vertical_spacing=0.15
    )
    
    labels = ['Not Started', 'Learning', 'Mastered']
    values = [5, 15, 10]
    colors = ['#ff6b6b', '#4ecdc4', '#45b7d1']
    
    fig.add_trace(go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        marker_colors=colors,
        textinfo='label+percent',
        hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>',
        showlegend=False
    ), row=1, col=1)
    
    dates_bar = ['Today', 'Tomorrow', '04/20', '04/21', '04/22', '04/23', '04/24']
    counts_bar = [3, 5, 2, 7, 4, 6, 3]
    
    fig.add_trace(go.Bar(
        x=dates_bar,
        y=counts_bar,
        marker=dict(color='#5470c6', opacity=0.8),
        text=counts_bar,
        textposition='outside',
        hovertemplate='<b>%{x}</b><br>Words to review: %{y}<extra></extra>',
        showlegend=False
    ), row=1, col=2)
    
    dates_line = ['04/12', '04/13', '04/14', '04/15', '04/16', '04/17', '04/18']
    counts_line = [5, 8, 3, 10, 6, 12, 7]
    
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
        hovertemplate='<b>Date: %{x}</b><br>New Words: %{y}<extra></extra>',
        showlegend=False
    ), row=2, col=1)
    
    table_data = [
        ['Item', 'Value'],
        ['Total Words', '30'],
        ['Mastered', '10'],
        ['Learning', '15'],
        ['Not Started', '5'],
        ['Review Today', '3'],
        ['Mastery Rate', '33.3%']
    ]
    
    fig.add_trace(go.Table(
        header=dict(
            values=table_data[0],
            fill_color='#5470c6',
            font=dict(color='white', size=13),
            align='center',
            height=35
        ),
        cells=dict(
            values=[list(row) for row in zip(*table_data[1:])],
            fill_color=[['#f8f9fa', '#ffffff'] * 10],
            font=dict(size=12),
            align=['left', 'center'],
            height=30
        )
    ), row=2, col=2)
    
    fig.update_layout(
        title=dict(
            text='Learning Analytics Dashboard',
            font=dict(size=28, color='#333'),
            x=0.5,
            y=0.98
        ),
        template='plotly_white',
        height=800,
        showlegend=False
    )
    
    html_path = "test_plotly_dashboard.html"
    fig.write_html(html_path)
    print(f"  [OK] Dashboard created: {html_path}")
    return True

if __name__ == "__main__":
    results = []
    results.append(test_plotly_pie())
    results.append(test_plotly_bar())
    results.append(test_plotly_line())
    results.append(test_plotly_dashboard())
    
    print("\n" + "=" * 60)
    if all(results):
        print("[OK] All Plotly chart tests passed!")
        print("\n[Tips]")
        print("   1. Open the generated HTML files to view interactive charts")
        print("   2. Hover over data points to see details")
        print("   3. Use mouse wheel to zoom in/out")
        print("   4. Click camera icon in toolbar to export images")
    else:
        print("[Warning] Some tests failed")
    print("=" * 60)
