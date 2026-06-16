import requests
from config import PUSHPLUS_TOKEN

def send_notify(title, content):
    """发送 PushPlus 通知到微信"""
    if not PUSHPLUS_TOKEN:
        print("[警告] PUSHPLUS_TOKEN 未设置，跳过通知")
        return False
    
    url = "http://www.pushplus.plus/send"
    data = {
        "token": PUSHPLUS_TOKEN,
        "title": title,
        "content": content,
        "template": "markdown"
    }
    
    try:
        resp = requests.post(url, json=data, timeout=10)
        result = resp.json()
        if result.get("code") == 200:
            print("[通知] 发送成功")
            return True
        else:
            print(f"[通知] 发送失败: {result}")
            return False
    except Exception as e:
        print(f"[通知] 异常: {e}")
        return False

if __name__ == "__main__":
    send_notify("测试", "监控脚本运行正常")
