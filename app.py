from flask import Flask, request, jsonify
import json
import os
import uuid
import socket
from datetime import datetime
import random
from pyngrok import ngrok

app = Flask(__name__)

# 数据文件路径
DATA_FILE = 'cards.json'

# 音乐配置 - 使用您想要的音乐
MUSIC_CONFIG = {
    'music1': {
        'name': 'The Truth That You Leave',
        'url': 'https://music.163.com/song/media/outer/url?id=410518453.mp3'
    },
    'music2': {
        'name': '爸爸妈妈', 
        'url': 'https://music.163.com/song/media/outer/url?id=407450223.mp3'
    },
    'music3': {
        'name': '温馨钢琴曲',
        'url': 'https://music.163.com/song/media/outer/url?id=1334647783.mp3'
    },
    'music4': {
        'name': '治愈纯音乐',
        'url': 'https://music.163.com/song/media/outer/url?id=25706282.mp3'
    }
}

def load_cards():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_cards(cards_data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(cards_data, f, ensure_ascii=False, indent=2)

# 前端生成器页面保持不变
FRONTEND_HTML = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>温馨卡片生成器</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Microsoft YaHei', sans-serif; }
        body { background: linear-gradient(135deg, #f5f7fa, #c3cfe2); min-height: 100vh; padding: 20px; }
        .container { max-width: 400px; margin: 0 auto; background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.1); }
        .header { background: linear-gradient(135deg, #ff9a9e, #fad0c4); padding: 20px; text-align: center; color: white; }
        .step { display: none; padding: 25px; }
        .step.active { display: block; animation: fadeIn 0.5s; }
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        input, textarea, select, button { width: 100%; padding: 12px; margin: 8px 0; border: 1px solid #ddd; border-radius: 8px; font-size: 16px; }
        button { background: linear-gradient(135deg, #ff9a9e, #fad0c4); color: white; border: none; cursor: pointer; transition: all 0.3s; }
        button:hover { transform: translateY(-2px); box-shadow: 0 5px 15px rgba(255,107,107,0.3); }
        .btn-prev { background: #6c757d; }
        .buttons { display: flex; gap: 10px; margin-top: 20px; }
        .color-options { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin: 15px 0; }
        .color-option { height: 60px; border-radius: 8px; cursor: pointer; display: flex; align-items: center; justify-content: center; color: white; transition: all 0.3s; }
        .color-option:hover { transform: scale(1.05); }
        .color-option.selected { border: 3px solid white; box-shadow: 0 0 10px rgba(0,0,0,0.2); }
        .music-options { margin: 15px 0; }
        .music-option { padding: 12px; border: 1px solid #ddd; border-radius: 8px; margin: 8px 0; cursor: pointer; transition: all 0.3s; }
        .music-option:hover { border-color: #ff9a9e; background: rgba(255,154,158,0.05); }
        .music-option.selected { border-color: #ff9a9e; background: rgba(255,154,158,0.1); }
        .preview { background: linear-gradient(135deg, #ff9a9e, #fad0c4); padding: 30px; border-radius: 10px; color: white; text-align: center; margin: 15px 0; }
        .share-link { background: #f8f9fa; padding: 15px; border-radius: 8px; word-break: break-all; margin: 15px 0; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💝 温馨卡片生成器</h1>
            <p>制作专属卡片，送给特别的人</p>
        </div>
        
        <div class="step active" id="step1">
            <h3>👤 输入朋友名字</h3>
            <input type="text" id="friendName" placeholder="请输入朋友的名字">
            <div class="buttons">
                <div style="flex:1"></div>
                <button onclick="nextStep(2)">下一步</button>
            </div>
        </div>
        
        <div class="step" id="step2">
            <h3>🎨 选择卡片颜色</h3>
            <div class="color-options">
                <div class="color-option selected" style="background:linear-gradient(135deg,#ff9a9e,#fad0c4)" data-color="pink">温柔粉</div>
                <div class="color-option" style="background:linear-gradient(135deg,#a1c4fd,#c2e9fb)" data-color="blue">天空蓝</div>
                <div class="color-option" style="background:linear-gradient(135deg,#ffd1ff,#fad0c4)" data-color="purple">梦幻紫</div>
                <div class="color-option" style="background:linear-gradient(135deg,#84fab0,#8fd3f4)" data-color="green">清新绿</div>
                <div class="color-option" style="background:linear-gradient(135deg,#ffecd2,#fcb69f)" data-color="orange">阳光黄</div>
                <div class="color-option" style="background:linear-gradient(135deg,#f6d365,#fda085)" data-color="random">随机色</div>
            </div>
            <div class="buttons">
                <button class="btn-prev" onclick="prevStep(1)">上一步</button>
                <button onclick="nextStep(3)">下一步</button>
            </div>
        </div>
        
        <div class="step" id="step3">
            <h3>🎵 选择背景音乐</h3>
            <div class="music-options">
                <div class="music-option selected" data-music="music1">
                    <i class="fas fa-music"></i> The Truth That You Leave
                </div>
                <div class="music-option" data-music="music2">
                    <i class="fas fa-music"></i> 爸爸妈妈
                </div>
                <div class="music-option" data-music="music3">
                    <i class="fas fa-music"></i> 温馨钢琴曲
                </div>
                <div class="music-option" data-music="music4">
                    <i class="fas fa-music"></i> 治愈纯音乐
                </div>
                <div class="music-option" data-music="none">
                    <i class="fas fa-ban"></i> 无音乐
                </div>
            </div>
            <div class="buttons">
                <button class="btn-prev" onclick="prevStep(2)">上一步</button>
                <button onclick="nextStep(4)">下一步</button>
            </div>
        </div>
        
        <div class="step" id="step4">
            <h3>💌 写祝福语</h3>
            <textarea id="message" placeholder="输入你想对朋友说的话..." rows="4"></textarea>
            <button onclick="addMessage()" style="background:#4ecdc4"><i class="fas fa-plus"></i> 添加更多祝福</button>
            <div id="messagesList"></div>
            <div class="buttons">
                <button class="btn-prev" onclick="prevStep(3)">上一步</button>
                <button onclick="nextStep(5)">下一步</button>
            </div>
        </div>
        
        <div class="step" id="step5">
            <h3>👀 预览卡片</h3>
            <div class="preview" id="cardPreview">
                <h3 id="previewName">朋友</h3>
                <p id="previewMsg">祝福语将显示在这里</p>
            </div>
            <div class="buttons">
                <button class="btn-prev" onclick="prevStep(4)">上一步</button>
                <button onclick="generateCard()">生成分享链接</button>
            </div>
        </div>
        
        <div class="step" id="step6">
            <h3>🎊 生成成功！</h3>
            <p>复制链接发送给朋友：</p>
            <div class="share-link" id="shareLink"></div>
            <button onclick="copyLink()"><i class="fas fa-copy"></i> 复制链接</button>
            <button onclick="resetApp()" style="background:#28a745"><i class="fas fa-plus"></i> 创建新卡片</button>
        </div>
    </div>

    <script>
        let currentStep = 1;
        let selectedColor = 'pink';
        let selectedMusic = 'music1';
        let messages = [];
        
        function nextStep(step) {
            const currentEl = document.getElementById('step' + currentStep);
            const nextEl = document.getElementById('step' + step);
            
            if (currentEl && nextEl) {
                currentEl.classList.remove('active');
                nextEl.classList.add('active');
                currentStep = step;
                updatePreview();
            }
        }
        
        function prevStep(step) {
            const currentEl = document.getElementById('step' + currentStep);
            const prevEl = document.getElementById('step' + step);
            
            if (currentEl && prevEl) {
                currentEl.classList.remove('active');
                prevEl.classList.add('active');
                currentStep = step;
            }
        }
        
        document.querySelectorAll('.color-option').forEach(option => {
            option.addEventListener('click', function() {
                document.querySelectorAll('.color-option').forEach(opt => {
                    opt.classList.remove('selected');
                });
                this.classList.add('selected');
                selectedColor = this.getAttribute('data-color');
                updatePreview();
            });
        });
        
        document.querySelectorAll('.music-option').forEach(option => {
            option.addEventListener('click', function() {
                document.querySelectorAll('.music-option').forEach(opt => {
                    opt.classList.remove('selected');
                });
                this.classList.add('selected');
                selectedMusic = this.getAttribute('data-music');
            });
        });
        
        function addMessage() {
            const message = document.getElementById('message').value.trim();
            if (message) {
                messages.push(message);
                updateMessagesList();
                document.getElementById('message').value = '';
                updatePreview();
            }
        }
        
        function updateMessagesList() {
            const list = document.getElementById('messagesList');
            list.innerHTML = messages.map((msg, index) => 
                `<div style="background:#f8f9fa; padding:10px; margin:5px 0; border-radius:5px; display:flex; justify-content:space-between;">
                    <span>${msg}</span>
                    <button onclick="removeMessage(${index})" style="width:auto; padding:5px 10px; background:#ff6b6b;">删除</button>
                </div>`
            ).join('');
        }
        
        function removeMessage(index) {
            messages.splice(index, 1);
            updateMessagesList();
            updatePreview();
        }
        
        function updatePreview() {
            const preview = document.getElementById('cardPreview');
            const name = document.getElementById('friendName').value || '朋友';
            const firstMessage = messages[0] || '祝福语将显示在这里';
            
            document.getElementById('previewName').textContent = name;
            document.getElementById('previewMsg').textContent = firstMessage;
            
            const colors = {
                'pink': 'linear-gradient(135deg, #ff9a9e, #fad0c4)',
                'blue': 'linear-gradient(135deg, #a1c4fd, #c2e9fb)',
                'purple': 'linear-gradient(135deg, #ffd1ff, #fad0c4)',
                'green': 'linear-gradient(135deg, #84fab0, #8fd3f4)',
                'orange': 'linear-gradient(135deg, #ffecd2, #fcb69f)',
                'random': 'linear-gradient(135deg, #f6d365, #fda085)'
            };
            preview.style.background = colors[selectedColor] || colors.pink;
        }
        
        async function generateCard() {
            const friendName = document.getElementById('friendName').value || '朋友';
            
            if (messages.length === 0) {
                alert('请至少输入一条祝福语！');
                return;
            }
            
            const cardData = {
                friend_name: friendName,
                color: selectedColor,
                music: selectedMusic,
                messages: messages
            };
            
            try {
                const response = await fetch('/create', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(cardData)
                });
                
                const result = await response.json();
                if (result.success) {
                    document.getElementById('shareLink').textContent = result.share_url;
                    nextStep(6);
                } else {
                    alert('生成失败：' + result.error);
                }
            } catch (error) {
                alert('网络错误：' + error.message);
            }
        }
        
        function copyLink() {
            const link = document.getElementById('shareLink').textContent;
            navigator.clipboard.writeText(link).then(() => {
                alert('链接已复制到剪贴板！\\n\\n现在可以发送给朋友了！');
            });
        }
        
        function resetApp() {
            document.getElementById('friendName').value = '';
            document.getElementById('message').value = '';
            messages = [];
            selectedColor = 'pink';
            selectedMusic = 'music1';
            
            document.querySelectorAll('.color-option').forEach(opt => opt.classList.remove('selected'));
            document.querySelector('.color-option[data-color="pink"]').classList.add('selected');
            document.querySelectorAll('.music-option').forEach(opt => opt.classList.remove('selected'));
            document.querySelector('.music-option[data-music="music1"]').classList.add('selected');
            document.getElementById('messagesList').innerHTML = '';
            
            document.querySelectorAll('.step').forEach(step => step.classList.remove('active'));
            currentStep = 1;
            document.getElementById('step1').classList.add('active');
        }
        
        document.addEventListener('DOMContentLoaded', function() {
            updateMessagesList();
        });
    </script>
</body>
</html>
'''

# 全局变量存储公网URL
PUBLIC_URL = None

@app.route('/')
def index():
    return FRONTEND_HTML

@app.route('/create', methods=['POST'])
def create_card():
    try:
        card_data = request.json
        
        card_id = str(uuid.uuid4())[:8]
        card_data['created_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        card_data['card_id'] = card_id
        
        cards = load_cards()
        cards[card_id] = card_data
        save_cards(cards)
        
        # 使用公网URL生成分享链接
        if PUBLIC_URL:
            share_url = f"{PUBLIC_URL}/card/{card_id}"
        else:
            # 如果没有公网URL，使用当前请求的host
            share_url = f"http://{request.host}/card/{card_id}"
        
        return jsonify({
            'success': True,
            'share_url': share_url,
            'card_id': card_id
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/card/<card_id>')
def view_card(card_id):
    cards = load_cards()
    
    if card_id not in cards:
        return "卡片不存在", 404
    
    card = cards[card_id]
    
    # 根据截图提取的浅色系颜色
    color_palette = [
        '#e8f5e8', '#d4edda', '#c8e6c9',  # 浅绿色
        '#fff9c4', '#fff3cd',              # 浅黄色
        '#fce4ec', '#f8bbd9',              # 浅粉色
        '#f3e5f5', '#e1bee7'               # 浅紫色
    ]
    
    # 为每个消息生成随机位置
    message_positions = []
    for i in range(len(card['messages'])):
        left = random.randint(5, 65)
        top = random.randint(5, 80)
        z_index = i + 1
        message_positions.append({
            'left': left,
            'top': top,
            'z_index': z_index
        })
    
    # 返回卡片展示页面（这里简化显示，您可以用之前的完整代码）
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>来自{card['friend_name']}的温柔提醒</title>
        <style>
            body {{ 
                margin: 0; 
                padding: 20px; 
                background: white;
                min-height: 100vh; 
                font-family: 'Microsoft YaHei', sans-serif; 
                color: #333;
            }}
            .container {{ max-width: 100%; text-align: center; }}
            .message {{
                background: #e8f5e8; 
                padding: 15px; 
                margin: 10px 0; 
                border-radius: 10px;
                display: inline-block;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>来自朋友的温柔提醒</h1>
            <p>{card['friend_name']}为你准备了一些温暖的话语</p>
            <div>
                {"".join(f'<div class="message">{msg}</div>' for msg in card['messages'])}
            </div>
        </div>
    </body>
    </html>
    '''

if __name__ == '__main__':
    if not os.path.exists(DATA_FILE):
        save_cards({})
    
    try:
        # 启动 ngrok 隧道
        PUBLIC_URL = ngrok.connect(5000).public_url
        print("=" * 60)
        print("🎉 温馨卡片生成器启动成功！")
        print("💻 本地访问: http://localhost:5000")
        print("🌐 公网访问: {}".format(PUBLIC_URL))
        print("")
        print("🎵 当前音乐：")
        print("   • The Truth That You Leave")
        print("   • 爸爸妈妈")
        print("   • 温馨钢琴曲")
        print("   • 治愈纯音乐")
        print("")
        print("📝 使用方法：")
        print("   1. 复制上面的公网链接发送给朋友")
        print("   2. 朋友在任何地方都能访问")
        print("")
        print("💡 按 Ctrl+C 停止服务器")
        print("=" * 60)
    except Exception as e:
        print("=" * 60)
        print("⚠️  无法启动公网访问，请安装 ngrok：")
        print("   pip install pyngrok")
        print("")
        print("💻 本地访问: http://localhost:5000")
        print("🌐 朋友需要和您在同一个网络才能访问")
        print("=" * 60)
        PUBLIC_URL = None
    
    app.run(debug=True, host='0.0.0.0', port=5000)