"""
LINE 食べログ口コミボット メインアプリ
"""

import os
from flask import Flask, request, abort
from dotenv import load_dotenv
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import MessageEvent, TextMessage, ImageMessage, TextSendMessage
from bot import handle_message, handle_image

load_dotenv()

app = Flask(__name__)

# LINE Bot APIの初期化
LINE_CHANNEL_ACCESS_TOKEN = os.getenv('LINE_CHANNEL_ACCESS_TOKEN')
LINE_CHANNEL_SECRET = os.getenv('LINE_CHANNEL_SECRET')

if not LINE_CHANNEL_ACCESS_TOKEN or not LINE_CHANNEL_SECRET:
    print("⚠️  警告: LINE_CHANNEL_ACCESS_TOKEN または LINE_CHANNEL_SECRET が設定されていません")
    print(".env ファイルを確認してください")

line_bot_api = LineBotApi(LINE_CHANNEL_ACCESS_TOKEN)
webhook_handler = WebhookHandler(LINE_CHANNEL_SECRET)


@app.route('/webhook', methods=['POST'])
def webhook():
    """
    LINEからのWebhook受信
    """
    signature = request.headers.get('X-Line-Signature', '')

    try:
        webhook_handler.handle(request.get_data(as_text=True), signature)
    except InvalidSignatureError:
        print("Invalid signature. Please check your channel access token/channel secret.")
        abort(400)

    return 'OK'


@webhook_handler.add(MessageEvent, message=TextMessage)
def handle_text_message(event):
    """テキストメッセージを処理"""
    user_id = event.source.user_id
    text = event.message.text

    # ボットで処理
    reply_text, _ = handle_message(user_id, text)

    # LINEに返信
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_text)
    )


@webhook_handler.add(MessageEvent, message=ImageMessage)
def handle_image_message(event):
    """画像メッセージ（レシート）を処理"""
    user_id = event.source.user_id

    # 画像を取得（簡易版：ダミーデータを使用）
    # 本来はline_bot_api.get_message_content(event.message.id)で取得
    image_data = None

    # ボットで処理
    reply_text = handle_image(user_id, image_data)

    # LINEに返信
    line_bot_api.reply_message(
        event.reply_token,
        TextSendMessage(text=reply_text)
    )


@app.route('/', methods=['GET'])
def index():
    """ヘルスチェック"""
    return 'OK', 200


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
