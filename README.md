# soul-brighten 自動投稿システム

soul-brighten.com の名言を X・Instagram・YouTube に自動投稿するシステム。

## システム構成

| | X | Instagram + YouTube |
|--|---|---------------------|
| 形式 | 静止画（縦書き・1:1） | 縦動画（9:16・30秒） |
| 背景 | クリーム＋明朝体 | 暗背景＋パーティクル |
| 頻度 | 1日5回（7/10/12/18/21時） | 1日1回（21時） |
| 実行 | GitHub Actions | GitHub Actions |

---

## 初期設定手順

### Step 1. GitHubリポジトリを作る

1. GitHubで新しいリポジトリを作成（**Public** にする）
2. このフォルダの中身をすべてpush

```bash
cd /path/to/このフォルダ
git init
git add .
git commit -m "initial commit"
git remote add origin https://github.com/あなたのユーザー名/リポジトリ名.git
git push -u origin main
```

---

### Step 2. X（Twitter）API の取得

1. https://developer.twitter.com/en/portal/dashboard にアクセス
2. 「Create Project」→ App を作成
3. 「User authentication settings」で OAuth 1.0a を有効化
4. 「Keys and Tokens」から以下を取得：
   - `API Key` → `X_API_KEY`
   - `API Key Secret` → `X_API_SECRET`
   - `Access Token` → `X_ACCESS_TOKEN`
   - `Access Token Secret` → `X_ACCESS_TOKEN_SECRET`

> ⚠️ App の Permissions を **Read and Write** に設定すること

---

### Step 3. Instagram API の設定

**前提：** Instagram ビジネスアカウント + Facebook ページが連携済みであること

1. https://developers.facebook.com/ でアプリを作成
2. 「Instagram Graph API」を追加
3. 「Instagram ビジネスアカウントID」を確認：
   - Instagram アプリ → プロフィール → 詳細設定 → ビジネスID
   - → `INSTAGRAM_BUSINESS_ACCOUNT_ID`
4. アクセストークンを取得（有効期限60日）：
   - Graph API Explorer で `instagram_basic,instagram_content_publish` スコープを付与
   - → `INSTAGRAM_ACCESS_TOKEN`

> ⚠️ アクセストークンは60日で期限切れ。期限前に更新が必要。

---

### Step 4. YouTube API の設定

1. https://console.cloud.google.com/ でプロジェクト作成
2. 「YouTube Data API v3」を有効化
3. 「認証情報」→「OAuth 2.0 クライアントID」を作成（種類：デスクトップアプリ）
4. クライアントID・シークレットをメモ

リフレッシュトークンの取得（初回のみ、ローカルで実行）：

```bash
pip install google-auth-oauthlib
python -c "
from google_auth_oauthlib.flow import InstalledAppFlow
flow = InstalledAppFlow.from_client_secrets_file(
    'client_secrets.json',
    scopes=['https://www.googleapis.com/auth/youtube.upload']
)
creds = flow.run_local_server(port=0)
print('REFRESH_TOKEN:', creds.refresh_token)
"
```

取得した値：
- `YOUTUBE_CLIENT_ID`
- `YOUTUBE_CLIENT_SECRET`
- `YOUTUBE_REFRESH_TOKEN`

---

### Step 5. GitHub Secrets に登録

リポジトリの「Settings」→「Secrets and variables」→「Actions」→「New repository secret」

| Secret名 | 内容 |
|----------|------|
| `X_API_KEY` | X API Key |
| `X_API_SECRET` | X API Key Secret |
| `X_ACCESS_TOKEN` | X Access Token |
| `X_ACCESS_TOKEN_SECRET` | X Access Token Secret |
| `INSTAGRAM_ACCESS_TOKEN` | Instagram アクセストークン |
| `INSTAGRAM_BUSINESS_ACCOUNT_ID` | Instagram ビジネスアカウントID |
| `YOUTUBE_CLIENT_ID` | YouTube OAuth クライアントID |
| `YOUTUBE_CLIENT_SECRET` | YouTube OAuth クライアントシークレット |
| `YOUTUBE_REFRESH_TOKEN` | YouTube リフレッシュトークン |

---

### Step 6. 動作確認

GitHubリポジトリの「Actions」タブ →「X自動投稿」→「Run workflow」で手動実行して確認。

---

## ローカルでテスト

```bash
# パッケージインストール
pip install -r requirements.txt
playwright install chromium

# macOS用フォントインストール（初回のみ）
brew install --cask font-noto-serif-cjk-jp

# X用画像のテスト生成
python src/generate_image.py

# 動画のテスト生成（ffmpegが必要）
# brew install ffmpeg
python src/generate_video.py
```

---

## よくある質問

**Q: GitHub Actions が動かない**  
A: リポジトリが Public になっているか確認。Private の場合は月500分の制限あり。

**Q: 投稿が重複する**  
A: 同じ日・同じ時間帯は常に同じ名言が選ばれる仕様（冪等性）。翌日には変わる。

**Q: Instagram のトークンが切れた**  
A: 60日ごとに Step 3 の手順でトークンを更新し、Secrets を更新する。

**Q: 日本語フォントが崩れる**  
A: GitHub Actions では自動インストールされる。ローカルは `brew install --cask font-noto-serif-cjk-jp` で解決。
