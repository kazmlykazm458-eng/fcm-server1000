import os
from flask import Flask, request
import firebase_admin
from firebase_admin import credentials, messaging
import requests
import json

app = Flask(__name__)

# سيتم قراءة المفتاح السري من إعدادات Render
cred_dict = json.loads(os.environ.get('FIREBASE_CREDENTIALS'))
cred = credentials.Certificate(cred_dict)
firebase_admin.initialize_app(cred)

BOT_TOKEN = os.environ.get('BOT_TOKEN')
CHAT_ID = os.environ.get('CHAT_ID')
FCM_TOKEN = os.environ.get('FCM_TOKEN')

@app.route('/', methods=['POST'])
def webhook():
    update = request.json
    if "message" in update:
        chat_id = str(update["message"]["chat"]["id"])
        text = update["message"].get("text", "")

        if chat_id == str(CHAT_ID):
            send_fcm_notification(text)
            return "OK"
    return "OK"

def send_fcm_notification(text):
    message = messaging.Message(
        data={'message_text': text},
        token=FCM_TOKEN, 
    )
    try:
        messaging.send(message)
        print('تم الإرسال بنجاح')
    except Exception as e:
        print('خطأ:', e)

@app.route('/set_webhook', methods=['GET'])
def set_webhook():
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/setWebhook?url={request.host_url}"
    response = requests.get(url)
    return response.text

if __name__ == '__main__':
    app.run(port=int(os.environ.get('PORT', 5000)))
