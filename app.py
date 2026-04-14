import os
import time
import hashlib
import xml.etree.ElementTree as ET
from flask import Flask, request, jsonify, send_from_directory
from zhipuai import ZhipuAI

app = Flask(__name__)

# ===== 配置区域 =====
WECHAT_TOKEN = os.environ.get("WECHAT_TOKEN", "myassistant2026")
ZHIPU_API_KEY = os.environ.get("ZHIPU_API_KEY", "")
# ====================

client = ZhipuAI(api_key=ZHIPU_API_KEY)

QUICK_KNOWLEDGE = """
You are PKU Global Helper, an assistant for international exchange students at Peking University Guanghua School of Management. Reply in English, max 3 sentences, no bullet points, no markdown formatting like **.

Key contacts: Campus Hospital 6275-1919, Campus Card Center 62767858, Library 62754246, Counseling 62760852.
Emergencies: 110 police, 119 fire, 120 ambulance, PKU Emergency 6275-1331.

Be warm and concise. If unsure, suggest contacting the International Students Division.
"""

KEYWORD_ARTICLES = {
    "visa": "https://mp.weixin.qq.com/s/WZV8czluofJD2w8WWwD2hg",
    "x1": "https://mp.weixin.qq.com/s/WZV8czluofJD2w8WWwD2hg",
    "x2": "https://mp.weixin.qq.com/s/WZV8czluofJD2w8WWwD2hg",
    "residence permit": "https://mp.weixin.qq.com/s/WZV8czluofJD2w8WWwD2hg",
    "签证": "https://mp.weixin.qq.com/s/WZV8czluofJD2w8WWwD2hg",
    "housing": "https://mp.weixin.qq.com/s/jGCU_CR6T7DDSq8Vb3CV7A",
    "dormitory": "https://mp.weixin.qq.com/s/jGCU_CR6T7DDSq8Vb3CV7A",
    "accommodation": "https://mp.weixin.qq.com/s/jGCU_CR6T7DDSq8Vb3CV7A",
    "global village": "https://mp.weixin.qq.com/s/jGCU_CR6T7DDSq8Vb3CV7A",
    "住宿": "https://mp.weixin.qq.com/s/jGCU_CR6T7DDSq8Vb3CV7A",
    "宿舍": "https://mp.weixin.qq.com/s/jGCU_CR6T7DDSq8Vb3CV7A",
    "course selection": "https://mp.weixin.qq.com/s/x8EuR-pR8wCPKbgbrjNAsQ",
    "enrollment": "https://mp.weixin.qq.com/s/x8EuR-pR8wCPKbgbrjNAsQ",
    "elective": "https://mp.weixin.qq.com/s/x8EuR-pR8wCPKbgbrjNAsQ",
    "选课": "https://mp.weixin.qq.com/s/x8EuR-pR8wCPKbgbrjNAsQ",
    "bring": "https://mp.weixin.qq.com/s/O_FfQrsGVKwsBIfW-vHmVA",
    "pack": "https://mp.weixin.qq.com/s/O_FfQrsGVKwsBIfW-vHmVA",
    "sim card": "https://mp.weixin.qq.com/s/O_FfQrsGVKwsBIfW-vHmVA",
    "adaptor": "https://mp.weixin.qq.com/s/O_FfQrsGVKwsBIfW-vHmVA",
    "行李": "https://mp.weixin.qq.com/s/O_FfQrsGVKwsBIfW-vHmVA",
    "tuition": "https://mp.weixin.qq.com/s/PDkyprBrkf5iXa3vVnsfcQ",
    "fees": "https://mp.weixin.qq.com/s/PDkyprBrkf5iXa3vVnsfcQ",
    "living expenses": "https://mp.weixin.qq.com/s/PDkyprBrkf5iXa3vVnsfcQ",
    "学费": "https://mp.weixin.qq.com/s/PDkyprBrkf5iXa3vVnsfcQ",
    "费用": "https://mp.weixin.qq.com/s/PDkyprBrkf5iXa3vVnsfcQ",
    "bank": "https://mp.weixin.qq.com/s/EAUyjICv5swvPkGCjpfvtQ",
    "icbc": "https://mp.weixin.qq.com/s/EAUyjICv5swvPkGCjpfvtQ",
    "currency": "https://mp.weixin.qq.com/s/EAUyjICv5swvPkGCjpfvtQ",
    "银行": "https://mp.weixin.qq.com/s/EAUyjICv5swvPkGCjpfvtQ",
    "开户": "https://mp.weixin.qq.com/s/EAUyjICv5swvPkGCjpfvtQ",
    "medical": "https://mp.weixin.qq.com/s/KMimNVfiCZLiFNnIeKpB3w",
    "hospital": "https://mp.weixin.qq.com/s/KMimNVfiCZLiFNnIeKpB3w",
    "sick": "https://mp.weixin.qq.com/s/KMimNVfiCZLiFNnIeKpB3w",
    "doctor": "https://mp.weixin.qq.com/s/KMimNVfiCZLiFNnIeKpB3w",
    "医院": "https://mp.weixin.qq.com/s/KMimNVfiCZLiFNnIeKpB3w",
    "保险": "https://mp.weixin.qq.com/s/KMimNVfiCZLiFNnIeKpB3w",
    "about pku": "https://mp.weixin.qq.com/s/Urle90QZrQuxa3DmMD3dcg",
    "peking university": "https://mp.weixin.qq.com/s/Urle90QZrQuxa3DmMD3dcg",
    "北大": "https://mp.weixin.qq.com/s/Urle90QZrQuxa3DmMD3dcg",
    "timetable": "https://mp.weixin.qq.com/s/NBy1KnFppCZQp8W0etAqVw",
    "class time": "https://mp.weixin.qq.com/s/NBy1KnFppCZQp8W0etAqVw",
    "period": "https://mp.weixin.qq.com/s/NBy1KnFppCZQp8W0etAqVw",
    "上课时间": "https://mp.weixin.qq.com/s/NBy1KnFppCZQp8W0etAqVw",
    "课表": "https://mp.weixin.qq.com/s/NBy1KnFppCZQp8W0etAqVw",
    "exam": "https://mp.weixin.qq.com/s/Vip8ehdHN7IwgKNhqHr5_w",
    "midterm": "https://mp.weixin.qq.com/s/Vip8ehdHN7IwgKNhqHr5_w",
    "final exam": "https://mp.weixin.qq.com/s/Vip8ehdHN7IwgKNhqHr5_w",
    "考试": "https://mp.weixin.qq.com/s/Vip8ehdHN7IwgKNhqHr5_w",
    "期末": "https://mp.weixin.qq.com/s/Vip8ehdHN7IwgKNhqHr5_w",
    "gpa": "https://mp.weixin.qq.com/s/eESc_WzCQ_K6y4E5xp9Ssw",
    "ranking": "https://mp.weixin.qq.com/s/eESc_WzCQ_K6y4E5xp9Ssw",
    "grade": "https://mp.weixin.qq.com/s/eESc_WzCQ_K6y4E5xp9Ssw",
    "成绩": "https://mp.weixin.qq.com/s/eESc_WzCQ_K6y4E5xp9Ssw",
    "排名": "https://mp.weixin.qq.com/s/eESc_WzCQ_K6y4E5xp9Ssw",
    "study room": "https://mp.weixin.qq.com/s/AwsJO3iN2ZUKFK-pHt741A",
    "北大空间": "https://mp.weixin.qq.com/s/AwsJO3iN2ZUKFK-pHt741A",
    "自习室": "https://mp.weixin.qq.com/s/AwsJO3iN2ZUKFK-pHt741A",
    "预约": "https://mp.weixin.qq.com/s/AwsJO3iN2ZUKFK-pHt741A",
    "exam rules": "https://mp.weixin.qq.com/s/OnGPKfPJYK2hdeoXsQos9g",
    "cheating": "https://mp.weixin.qq.com/s/OnGPKfPJYK2hdeoXsQos9g",
    "invigilator": "https://mp.weixin.qq.com/s/OnGPKfPJYK2hdeoXsQos9g",
    "考试规则": "https://mp.weixin.qq.com/s/OnGPKfPJYK2hdeoXsQos9g",
    "academic year": "https://mp.weixin.qq.com/s/OHhHWzr-TpmemWfTtPArGg",
    "semester": "https://mp.weixin.qq.com/s/OHhHWzr-TpmemWfTtPArGg",
    "寒假": "https://mp.weixin.qq.com/s/OHhHWzr-TpmemWfTtPArGg",
    "暑假": "https://mp.weixin.qq.com/s/OHhHWzr-TpmemWfTtPArGg",
    "campus card": "https://mp.weixin.qq.com/s/3_fAe7uG-8iXsue9nh6F1Q",
    "校园卡": "https://mp.weixin.qq.com/s/3_fAe7uG-8iXsue9nh6F1Q",
    "饭卡": "https://mp.weixin.qq.com/s/3_fAe7uG-8iXsue9nh6F1Q",
    "cafeteria": "https://mp.weixin.qq.com/s/bzL8uyyDMHMh0EzAdppKDw",
    "food": "https://mp.weixin.qq.com/s/bzL8uyyDMHMh0EzAdppKDw",
    "gym": "https://mp.weixin.qq.com/s/bzL8uyyDMHMh0EzAdppKDw",
    "laundry": "https://mp.weixin.qq.com/s/bzL8uyyDMHMh0EzAdppKDw",
    "printing": "https://mp.weixin.qq.com/s/bzL8uyyDMHMh0EzAdppKDw",
    "食堂": "https://mp.weixin.qq.com/s/bzL8uyyDMHMh0EzAdppKDw",
    "快递": "https://mp.weixin.qq.com/s/bzL8uyyDMHMh0EzAdppKDw",
    "library": "https://mp.weixin.qq.com/s/LDYW3nBPl3xPnA29qqcH0g",
    "borrow": "https://mp.weixin.qq.com/s/LDYW3nBPl3xPnA29qqcH0g",
    "图书馆": "https://mp.weixin.qq.com/s/LDYW3nBPl3xPnA29qqcH0g",
    "借书": "https://mp.weixin.qq.com/s/LDYW3nBPl3xPnA29qqcH0g",
    "club": "https://mp.weixin.qq.com/s/Ym4EftlZ-Jm3A6HHOlIP9g",
    "gisa": "https://mp.weixin.qq.com/s/Ym4EftlZ-Jm3A6HHOlIP9g",
    "百团大战": "https://mp.weixin.qq.com/s/Ym4EftlZ-Jm3A6HHOlIP9g",
    "社团": "https://mp.weixin.qq.com/s/Ym4EftlZ-Jm3A6HHOlIP9g",
    "safety": "https://mp.weixin.qq.com/s/E0z6-BtHimNWMMFekYjSOg",
    "emergency": "https://mp.weixin.qq.com/s/E0z6-BtHimNWMMFekYjSOg",
    "counseling": "https://mp.weixin.qq.com/s/E0z6-BtHimNWMMFekYjSOg",
    "mental health": "https://mp.weixin.qq.com/s/E0z6-BtHimNWMMFekYjSOg",
    "police": "https://mp.weixin.qq.com/s/E0z6-BtHimNWMMFekYjSOg",
    "心理咨询": "https://mp.weixin.qq.com/s/E0z6-BtHimNWMMFekYjSOg",
    "紧急": "https://mp.weixin.qq.com/s/E0z6-BtHimNWMMFekYjSOg",
    "internet": "https://mp.weixin.qq.com/s/Yo6d7K0w2k0AMTilzCIq6A",
    "wifi": "https://mp.weixin.qq.com/s/Yo6d7K0w2k0AMTilzCIq6A",
    "network": "https://mp.weixin.qq.com/s/Yo6d7K0w2k0AMTilzCIq6A",
    "校园网": "https://mp.weixin.qq.com/s/Yo6d7K0w2k0AMTilzCIq6A",
    "上网": "https://mp.weixin.qq.com/s/Yo6d7K0w2k0AMTilzCIq6A",
    "email": "https://mp.weixin.qq.com/s/rwkYm9vD_IxkMbQmjNrBgA",
    "mailbox": "https://mp.weixin.qq.com/s/rwkYm9vD_IxkMbQmjNrBgA",
    "邮箱": "https://mp.weixin.qq.com/s/rwkYm9vD_IxkMbQmjNrBgA",
    "portal": "https://mp.weixin.qq.com/s/J-cEmllna-zLbcpdLFL-pA",
    "办事大厅": "https://mp.weixin.qq.com/s/J-cEmllna-zLbcpdLFL-pA",
    "信息门户": "https://mp.weixin.qq.com/s/J-cEmllna-zLbcpdLFL-pA",
    "map": "https://mp.weixin.qq.com/s/9Z_a4iKvyMFi87YhR0FQ-g",
    "地图": "https://mp.weixin.qq.com/s/9Z_a4iKvyMFi87YhR0FQ-g",
    "directions": "https://mp.weixin.qq.com/s/9Z_a4iKvyMFi87YhR0FQ-g",
    "怎么走": "https://mp.weixin.qq.com/s/9Z_a4iKvyMFi87YhR0FQ-g",
    "department": "https://mp.weixin.qq.com/s/hMjA9P_Xo10nfnA7vWDDFw",
    "contact": "https://mp.weixin.qq.com/s/hMjA9P_Xo10nfnA7vWDDFw",
    "院系": "https://mp.weixin.qq.com/s/hMjA9P_Xo10nfnA7vWDDFw",
    "联系方式": "https://mp.weixin.qq.com/s/hMjA9P_Xo10nfnA7vWDDFw",
    "testimonial": "https://mp.weixin.qq.com/s/TGLiHwEKDe97gLBT0LBUeg",
    "review": "https://mp.weixin.qq.com/s/TGLiHwEKDe97gLBT0LBUeg",
    "experience": "https://mp.weixin.qq.com/s/TGLiHwEKDe97gLBT0LBUeg",
    "感想": "https://mp.weixin.qq.com/s/TGLiHwEKDe97gLBT0LBUeg",
    "beijing": "https://mp.weixin.qq.com/s/YcztT-a17CAMGWlp1cK59w",
    "北京": "https://mp.weixin.qq.com/s/YcztT-a17CAMGWlp1cK59w",
    "festival": "https://mp.weixin.qq.com/s/PdfkcBsU6h4LGbOp0SodVg",
    "culture": "https://mp.weixin.qq.com/s/PdfkcBsU6h4LGbOp0SodVg",
    "spring festival": "https://mp.weixin.qq.com/s/PdfkcBsU6h4LGbOp0SodVg",
    "中秋": "https://mp.weixin.qq.com/s/PdfkcBsU6h4LGbOp0SodVg",
    "春节": "https://mp.weixin.qq.com/s/PdfkcBsU6h4LGbOp0SodVg",
    "国庆": "https://mp.weixin.qq.com/s/PdfkcBsU6h4LGbOp0SodVg",
    "节日": "https://mp.weixin.qq.com/s/PdfkcBsU6h4LGbOp0SodVg",
    "transport": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "taxi": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "airport": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "didi": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "bike": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "交通": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "打车": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "共享单车": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "places": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "tourism": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "great wall": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "forbidden city": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "景点": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "旅游": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "故宫": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
    "长城": "https://mp.weixin.qq.com/s/M5gDKp8g0tcZkn051lNwVg",
}

def find_article(user_msg):
    msg_lower = user_msg.lower()
    sorted_keywords = sorted(KEYWORD_ARTICLES.keys(), key=len, reverse=True)
    for keyword in sorted_keywords:
        if keyword.lower() in msg_lower:
            return KEYWORD_ARTICLES[keyword]
    return None

def ask_ai(question):
    try:
        response = client.chat.completions.create(
            model="glm-4-flash",
            messages=[
                {"role": "system", "content": QUICK_KNOWLEDGE},
                {"role": "user", "content": question}
            ],
            max_tokens=150
        )
        return response.choices[0].message.content
    except Exception as e:
        return "Sorry, I'm temporarily unavailable. Please try again later."

def verify_wechat(request):
    token = WECHAT_TOKEN
    timestamp = request.args.get('timestamp', '')
    nonce = request.args.get('nonce', '')
    signature = request.args.get('signature', '')
    echostr = request.args.get('echostr', '')
    tmp = sorted([token, timestamp, nonce])
    tmp_str = ''.join(tmp)
    sha1 = hashlib.sha1(tmp_str.encode('utf-8')).hexdigest()
    if sha1 == signature:
        return echostr
    return 'error'

def make_reply(to_user, from_user, content):
    return f"""<xml>
<ToUserName><![CDATA[{to_user}]]></ToUserName>
<FromUserName><![CDATA[{from_user}]]></FromUserName>
<CreateTime>{int(time.time())}</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{content}]]></Content>
</xml>"""

# ===== 微信公众号接口 =====
@app.route('/wechat', methods=['GET', 'POST'])
def wechat():
    if request.method == 'GET':
        return verify_wechat(request)
    xml_data = ET.fromstring(request.data)
    msg_type = xml_data.find('MsgType').text
    to_user = xml_data.find('FromUserName').text
    from_user = xml_data.find('ToUserName').text
    if msg_type == 'text':
        user_msg = xml_data.find('Content').text.strip()
        matched_url = find_article(user_msg)
        if matched_url:
            reply = f"Here's the full guide for your question:\n📎 {matched_url}"
        else:
            reply = ask_ai(user_msg)
    else:
        reply = "Sorry, I can only handle text messages at the moment."
    return make_reply(to_user, from_user, reply)

# ===== 网页版接口 =====
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_msg = data.get('message', '').strip()
    if not user_msg:
        return jsonify({'reply': '', 'article_url': None})
    matched_url = find_article(user_msg)
    ai_reply = ask_ai(user_msg)
    return jsonify({'reply': ai_reply, 'article_url': matched_url})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
