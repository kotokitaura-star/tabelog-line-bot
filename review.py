"""
レシート解析・口コミ文生成モジュール（ダミー版 → 後でClaude API対応）
"""

def analyze_receipt(image_data):
    """
    レシート画像からメニュー項目を抽出（ダミー版）
    後でClaude Vision APIに差し替え可能な設計
    """
    # 無料版：ダミーデータを返す
    return ["パスタ", "シーザーサラダ", "アイスコーヒー"]


def generate_review(shop_data):
    """
    口コミ文を生成（テンプレート版）

    Args:
        shop_data: {
            'shop_name': '○○レストラン',
            'visit_date': '2026-03-20',
            'day_of_week': '金',
            'visit_time': '19:00',
            'atmosphere': '落ち着いた雰囲気',
            'staff': '親切で丁寧',
            'menu_items': ['パスタ', 'サラダ'],
            'memo': 'パスタが絶品でした'
        }

    Returns:
        str: 生成された口コミ文
    """

    shop_name = shop_data.get('shop_name', '○○レストラン')
    visit_date = shop_data.get('visit_date', '')
    day_of_week = shop_data.get('day_of_week', '')
    visit_time = shop_data.get('visit_time', '')
    atmosphere = shop_data.get('atmosphere', '良い雰囲気')
    staff = shop_data.get('staff', '丁寧')
    menu_items = shop_data.get('menu_items', [])
    memo = shop_data.get('memo', '')

    # メニュー項目から2～3品を選定
    selected_items = menu_items[:3] if menu_items else ['料理']
    items_text = '、'.join(selected_items)

    # テンプレート版の口コミ文を生成
    review = f"""{shop_name}に{day_of_week}の{visit_time}頃訪問しました。

お店の雰囲気は{atmosphere}で、スタッフの対応は{staff}でした。

今回は{items_text}を注文しました。{memo}

{shop_name}はまた訪問したいお店です。"""

    return review
