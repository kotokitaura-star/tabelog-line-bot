"""
LINEボット会話フロー管理
"""

import json
import os
from pathlib import Path
from review import analyze_receipt, generate_review

SESSIONS_DIR = Path(__file__).parent / 'sessions'
SESSIONS_DIR.mkdir(exist_ok=True)

# 会話のステップ
STEPS = {
    'start': 'waiting_for_shop_name',
    'waiting_for_shop_name': 'waiting_for_visit_date',
    'waiting_for_visit_date': 'waiting_for_day_of_week',
    'waiting_for_day_of_week': 'waiting_for_visit_time',
    'waiting_for_visit_time': 'waiting_for_atmosphere',
    'waiting_for_atmosphere': 'waiting_for_staff',
    'waiting_for_staff': 'waiting_for_receipt',
    'waiting_for_receipt': 'waiting_for_memo',
    'waiting_for_memo': 'complete'
}


def get_session(user_id):
    """ユーザーセッションを取得"""
    session_file = SESSIONS_DIR / f'{user_id}.json'

    if session_file.exists():
        with open(session_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    else:
        return {
            'step': 'start',
            'data': {
                'shop_name': '',
                'visit_date': '',
                'day_of_week': '',
                'visit_time': '',
                'atmosphere': '',
                'staff': '',
                'menu_items': [],
                'memo': ''
            }
        }


def save_session(user_id, session):
    """ユーザーセッションを保存"""
    session_file = SESSIONS_DIR / f'{user_id}.json'
    with open(session_file, 'w', encoding='utf-8') as f:
        json.dump(session, f, ensure_ascii=False, indent=2)


def reset_session(user_id):
    """セッションをリセット"""
    session_file = SESSIONS_DIR / f'{user_id}.json'
    if session_file.exists():
        session_file.unlink()


def handle_message(user_id, text):
    """
    テキストメッセージを処理

    Returns:
        (reply_text, should_update_step): 返信テキストと、ステップ更新の必要性
    """

    session = get_session(user_id)
    current_step = session['step']
    data = session['data']

    # 「リセット」or「再開始」で会話をリセット
    if text in ['リセット', '再開始', '最初から']:
        reset_session(user_id)
        return get_initial_message(), True

    # 「再編集」で口コミを再生成
    if text == '再編集':
        review = generate_review(data)
        return f"【修正版口コミ】\n\n{review}\n\n気に入りましたか？\n「保存」と送信するか、「再編集」でもう一度生成できます。", False

    # 「保存」で完了
    if text == '保存':
        reset_session(user_id)
        return "ありがとうございました！口コミを食べログに投稿してください。\n\n新しい口コミを作成する場合は「開始」と送信してください。", True

    # ステップに応じた処理
    if current_step == 'start':
        reset_session(user_id)
        return get_initial_message(), True

    elif current_step == 'waiting_for_shop_name':
        data['shop_name'] = text
        session['step'] = STEPS[current_step]
        save_session(user_id, session)
        return "訪問日を教えてください（例: 2026-03-20）", False

    elif current_step == 'waiting_for_visit_date':
        data['visit_date'] = text
        session['step'] = STEPS[current_step]
        save_session(user_id, session)
        return "曜日を教えてください（例: 金）", False

    elif current_step == 'waiting_for_day_of_week':
        data['day_of_week'] = text
        session['step'] = STEPS[current_step]
        save_session(user_id, session)
        return "訪問時間を教えてください（例: 19:00）", False

    elif current_step == 'waiting_for_visit_time':
        data['visit_time'] = text
        session['step'] = STEPS[current_step]
        save_session(user_id, session)
        return "お店の雰囲気を教えてください（例: 落ち着いた雰囲気でおしゃれな内装）", False

    elif current_step == 'waiting_for_atmosphere':
        data['atmosphere'] = text
        session['step'] = STEPS[current_step]
        save_session(user_id, session)
        return "スタッフの様子を教えてください（例: 親切で丁寧な接客）", False

    elif current_step == 'waiting_for_staff':
        data['staff'] = text
        session['step'] = STEPS[current_step]
        save_session(user_id, session)
        return "レシートの写真を送ってください。", False

    elif current_step == 'waiting_for_receipt':
        # テキストメッセージが来たら、写真を待つ
        return "写真をお送りください。画像ファイルをアップロードしてください。", False

    elif current_step == 'waiting_for_memo':
        data['memo'] = text
        session['step'] = STEPS[current_step]
        save_session(user_id, session)

        # 口コミ文を生成
        review = generate_review(data)
        return f"【生成されたお店の口コミ】\n\n{review}\n\n気に入りましたか？\n「保存」で完了、「再編集」で修正版を生成できます。", False

    else:
        return "申し訳ありません。「開始」と送信して、もう一度始めてください。", True


def handle_image(user_id, image_data):
    """
    画像メッセージ（レシート）を処理
    """

    session = get_session(user_id)
    current_step = session['step']

    if current_step != 'waiting_for_receipt':
        return "現在、写真は受け付けていません。"

    # レシートを解析（ダミー版）
    menu_items = analyze_receipt(image_data)
    session['data']['menu_items'] = menu_items

    # 次のステップへ
    session['step'] = STEPS[current_step]
    save_session(user_id, session)

    items_text = '、'.join(menu_items) if menu_items else '（読み取れませんでした）'
    return f"レシートから以下の料理を読み取りました：\n{items_text}\n\n最後に、感想文を送ってください（自由に書いてOKです。例: パスタが絶品でした！また行きたいです）"


def get_initial_message():
    """初期メッセージを返す"""
    return """👋 食べログ口コミボットへようこそ！

このボットは、お店の情報とレシート写真、感想文から
食べログ向けの口コミ文を自動生成します。

店名を教えてください（例: ○○レストラン）"""
