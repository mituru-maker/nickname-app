# あだ名メーカー

Google Gemini AIを使った面白いあだ名生成アプリ

## ローカルでの実行方法

1. 依存関係をインストール
```bash
pip install -r requirements.txt
```

2. アプリを実行
```bash
streamlit run app.py
```

3. サイドバーからGoogle Gemini APIキーを入力

## Streamlit Cloudでのデプロイ方法

1. このリポジトリをGitHubにプッシュ
2. Streamlit Cloudで新しいアプリを作成
3. リポジトリを接続
4. SecretsにAPIキーを設定：

**Secretsの設定:**
```
GOOGLE_API_KEY=your-actual-api-key-here
```

## APIキーの取得方法

[Google AI Studio](https://aistudio.google.com/app/apikey) で無料APIキーを取得できます。

## 機能

- AIが個性的なあだ名を3つ生成
- 入力された名前と特徴を元にパーソナライズ
- 風船アニメーション付き
- レスポンシブデザイン

## 環境変数の優先順位

1. Streamlit Secrets (本番環境)
2. セッション状態 (開発時の保存)
3. 手動入力 (初回設定)
