#!/usr/bin/env python3
"""
手机电脑文本同步 - 本地服务器
运行后，用手机浏览器打开显示的地址即可使用。
"""
from flask import Flask, request, render_template_string
import datetime
import threading

app = Flask(__name__)

# 用一个简单的列表在内存中存储消息（重启服务会丢失）
messages = []

# 网页表单的HTML模板
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>发送消息到电脑</title>
    <style>
        body { font-family: sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 500px; margin: auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #333; text-align: center; }
        textarea { width: 100%; height: 120px; padding: 10px; margin: 15px 0; border: 1px solid #ddd; border-radius: 5px; font-size: 16px; box-sizing: border-box; }
        button { background: #4CAF50; color: white; border: none; padding: 12px 25px; font-size: 16px; border-radius: 5px; cursor: pointer; width: 100%; }
        button:hover { background: #45a049; }
        .status { margin-top: 20px; padding: 10px; border-radius: 5px; text-align: center; }
        .success { background: #d4edda; color: #155724; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📱 → 💻 发送消息</h1>
        <form method="POST" action="/send">
            <textarea name="message" placeholder="在这里输入你想同步到电脑的文本..." required></textarea>
            <button type="submit">发送到电脑</button>
        </form>
        {% if status %}
        <div class="status success">
            ✅ {{ status }}
        </div>
        {% endif %}
        <hr style="margin: 30px 0;">
        <div>
            <h3>最近收到的消息：</h3>
            <a href="/clear" style="font-size: 0.9em; color: #666;">(清空列表)</a>
            <ul>
                {% for msg in messages %}
                <li style="margin: 10px 0; padding: 10px; background: #f9f9f9; border-left: 4px solid #4CAF50;">
                    <small>[{{ msg.time }}]</small><br>{{ msg.text }}
                </li>
                {% endfor %}
            </ul>
        </div>
    </div>
</body>
</html>
'''

@app.route('/')
def index():
    """显示发送消息的主页"""
    return render_template_string(HTML_TEMPLATE, messages=reversed(messages[-10:]), status=None)

@app.route('/send', methods=['POST'])
def receive_message():
    """接收手机发来的消息"""
    user_message = request.form.get('message', '').strip()
    if user_message:
        # 存储消息（包含时间戳）
        messages.append({
            'time': datetime.datetime.now().strftime("%H:%M:%S"),
            'text': user_message
        })
        # 在电脑终端也打印出来，方便即时查看
        print(f"\n📱 收到新消息 [{messages[-1]['time']}]: {user_message}")
        return render_template_string(HTML_TEMPLATE, messages=reversed(messages[-10:]), status=f'消息已发送到电脑！ ({len(messages)}条)')
    return render_template_string(HTML_TEMPLATE, messages=reversed(messages[-10:]), status='消息不能为空！')

@app.route('/clear')
def clear_messages():
    """清空消息列表"""
    messages.clear()
    return render_template_string(HTML_TEMPLATE, messages=[], status='消息列表已清空。')

def print_local_ips():
    """打印本机IP地址，方便手机连接"""
    import socket
    hostname = socket.gethostname()
    print("=" * 60)
    print("✅ 本地消息同步服务器已启动！")
    print("📡 请确保手机和电脑连接在同一个Wi-Fi/网络下。")
    print("🌐 在手机浏览器中打开以下任一地址：")
    try:
        # 获取本机所有IP地址
        ips = socket.gethostbyname_ex(hostname)[2]
        for ip in ips:
            if not ip.startswith('127.'):  # 过滤掉本地回环地址
                print(f"   → http://{ip}:5000")
    except:
        pass
    print("   → http://localhost:5000  (仅限本机电脑访问)")
    print("=" * 60)

if __name__ == '__main__':
    # 启动前打印IP信息
    threading.Thread(target=print_local_ips).start()
    # 运行服务器，host='0.0.0.0' 允许所有网络接口访问
    app.run(host='0.0.0.0', port=5000, debug=False)