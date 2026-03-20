# LINE 食べログ口コミボット

LINEで写真・お店情報・感想文を送ると、食べログ向けの口コミ文を自動生成するLINEボット

## 機能

- 📝 **会話型フォーム**: お店情報を対話形式で入力
- 🖼️ **レシート解析**: レシート写真から料理名を抽出（ダミー版）
- ✍️ **感想文成形**: ユーザーの感想文を自然な日本語に成形
- 💾 **再編集機能**: 生成された口コミを何度でも再生成可能
- 🔄 **セッション管理**: ユーザーごとに入力状態を保存

## セットアップ手順

### 1. LINE公式アカウント設定

1. LINE Developers で新しいチャンネルを作成
2. チャンネルアクセストークンとシークレットを取得
3. Webhook URLを設定（後で）

### 2. ローカル環境設定

```bash
cd c:\src\kaihatu\tabelog-line-bot
pip install -r requirements.txt
```

### 3. 環境変数設定

`.env.example` をコピーして `.env` を作成：

```bash
copy .env.example .env
```

`.env` を編集：

```
LINE_CHANNEL_ACCESS_TOKEN=your_actual_token
LINE_CHANNEL_SECRET=your_actual_secret
FLASK_ENV=development
```

### 4. デプロイ（Render.com）

LINEボットはWebhookが必要なため、ローカルでは動作しません。Render.comにデプロイしてください。

#### 4.1 GitHub にプッシュ

```bash
cd c:\src\kaihatu\tabelog-line-bot
git init
git add .
git commit -m "Initial commit: LINE tabelog bot"
git remote add origin https://github.com/your-username/tabelog-line-bot.git
git push -u origin main
```

#### 4.2 Render.com で Web Service を作成

1. https://render.com にログイン
2. 「New +」→「Web Service」
3. GitHub リポジトリを接続
4. 設定：
   - **Name**: `tabelog-line-bot`
   - **Runtime**: Python 3.11
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
5. Environment Variables を設定：
   - `LINE_CHANNEL_ACCESS_TOKEN`: チャンネルアクセストークン
   - `LINE_CHANNEL_SECRET`: チャンネルシークレット
   - `FLASK_ENV`: development
6. デプロイ

#### 4.3 Webhook URL を設定

デプロイ完了後、Render のダッシュボードで発行された URL（例: `https://tabelog-line-bot-xxxxx.onrender.com`）を確認

LINE Developers のチャンネル設定で：
- **Webhook URL**: `https://tabelog-line-bot-xxxxx.onrender.com/webhook`

## 使い方

### ユーザー側

1. LINE公式アカウントを友達追加
2. 「開始」と送信
3. 対話形式でお店情報を入力
4. レシート写真を送信
5. 感想文を送信
6. 生成された口コミ文を確認
7. 「保存」で完了、または「再編集」で再生成

### 会話フロー例

```
ユーザー: 開始
ボット: 店名を教えてください
ユーザー: ○○レストラン
ボット: 訪問日を教えてください（例: 2026-03-20）
ユーザー: 2026-03-20
... 以下、曜日・時間・雰囲気・スタッフ対応を入力

ボット: レシートの写真を送ってください
ユーザー: [レシート写真をアップロード]
ボット: レシートから以下の料理を読み取りました...

ボット: 最後に、感想文を送ってください
ユーザー: パスタが絶品でした！また行きたいです
ボット: 【生成されたお店の口コミ】...

ユーザー: 保存
ボット: ありがとうございました！
```

## ファイル構成

```
tabelog-line-bot/
├── app.py              # Flask サーバー + LINE Webhook
├── bot.py              # ボットのロジック（会話フロー）
├── review.py           # レシート解析・口コミ生成
├── requirements.txt    # Python 依存パッケージ
├── .env.example        # 環境変数のサンプル
├── .env                # 環境変数（.envexampleをコピーして作成）
├── sessions/           # ユーザーセッション管理（自動作成）
└── README.md           # このファイル
```

## API仕様

### POST /webhook

LINEからのWebhook受信。自動で処理されます。

### GET /

ヘルスチェック。ローカルで以下にアクセス可能：

```
http://localhost:5000/
```

## セッション管理

ユーザーごとの入力状態は `sessions/{user_id}.json` に保存されます。

```json
{
  "step": "waiting_for_memo",
  "data": {
    "shop_name": "○○レストラン",
    "visit_date": "2026-03-20",
    "day_of_week": "金",
    "visit_time": "19:00",
    "atmosphere": "落ち着いた雰囲気",
    "staff": "親切で丁寧",
    "menu_items": ["パスタ", "サラダ"],
    "memo": ""
  }
}
```

## トラブルシューティング

### Webhook が受け取られない

- Render のデプロイログを確認（エラーがないか）
- LINE Developers の Webhook URL が正しいか確認
- `LINE_CHANNEL_ACCESS_TOKEN` と `LINE_CHANNEL_SECRET` が正しく設定されているか確認

### レシートが読み取られない

現在、ダミー版です。将来、Claude Vision APIを導入で実装します。

### セッションがリセットされる

セッションファイルが削除された可能性があります。もう一度「開始」と送信してください。

## 今後の改善

- [ ] Claude Vision API でレシート画像解析（現在：ダミーデータ）
- [ ] Claude API で感想文の自動成形（現在：テンプレート）
- [ ] 複数写真対応（現在：1枚）
- [ ] 撮影済み写真の確認画面
- [ ] 下書き一覧の保存・管理機能

## ライセンス

MIT License

## サポート

問題が発生した場合は、以下をご確認ください：
- LINE Bot SDK: https://github.com/line/line-bot-sdk-python
- Flask: https://flask.palletsprojects.com/
- Render.com: https://render.com/docs
