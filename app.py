import streamlit as st
import random
import google.generativeai as genai

# サイドバーにAPIキー入力
st.sidebar.title("🔑 API設定")

# 環境変数またはsecretsからAPIキーを取得
api_key_from_secrets = None
try:
    api_key_from_secrets = st.secrets["GOOGLE_API_KEY"]
except:
    pass

# セッション状態の初期化
if 'api_key_saved' not in st.session_state:
    st.session_state.api_key_saved = False

# APIキーの優先順位: 1.secrets > 2.セッション > 3.手動入力
if api_key_from_secrets:
    st.sidebar.success("✅ APIキーは環境変数から読み込み済みです")
    api_key = api_key_from_secrets
elif st.session_state.api_key_saved and 'saved_api_key' in st.session_state:
    st.sidebar.success("✅ APIキーは設定済みです")
    api_key = st.session_state.saved_api_key
    
    # APIキーを再設定するオプション
    if st.sidebar.button("APIキーを再設定"):
        st.session_state.api_key_saved = False
        st.session_state.saved_api_key = ""
        st.rerun()
else:
    api_key = st.sidebar.text_input("Google Gemini APIキーを入力", type="password", help="Google AI Studioで取得したAPIキーを入力してください")
    
    # APIキーを保存するボタン
    if st.sidebar.button("APIキーを設定"):
        if api_key:
            st.session_state.api_key_saved = True
            st.session_state.saved_api_key = api_key
            st.sidebar.success("✅ APIキーが保存されました！")
            st.rerun()
        else:
            st.sidebar.error("⚠️ APIキーを入力してください")

# メインコンテンツ
st.title("🎭 あだ名メーカー")
st.write("名前と特徴を入力して、AIが考えた面白いあだ名を生成しよう！")

# 入力フィールド
col1, col2 = st.columns(2)
with col1:
    name = st.text_input("名前を入力してください", placeholder="例: 田中太郎")
with col2:
    features = st.text_area("特徴や好きなことを入力", placeholder="例: カレーライスが好き、ゲームが得意、猫を飼っている、笑顔がかわいいなど")

# あだ名生成の単語リスト
prefix_words = [
    "超", "究極の", "伝説の", "神", "天才", "爆走", "電光石火の", 
    "無敵の", "熱血", "冷静", "ミラクル", "ハイパー", "ウルトラ",
    "スーパー", "メガ", "ギガ", "テラ", "アルティメット", "パーフェクト"
]

middle_words = [
    "カレー", "ラーメン", "寿司", "ゲーム", "アニメ", "漫画", "音楽", "映画",
    "スポーツ", "読書", "料理", "旅行", "写真", "プログラミング", "デザイン",
    "猫", "犬", "ハムスター", "パンダ", "ライオン", "ドラゴン", "ユニコーン",
    "星", "月", "太陽", "空", "海", "山", "森", "花", "虹", "雷"
]

suffix_words = [
    "マスター", "キング", "クイーン", "プリンス", "プリンセス", "ハンター",
    "ウォーリアー", "ナイト", "ウィザード", "メイジ", "ヒーロー", "レジェンド",
    "チャンピオン", "スター", "アイドル", "アーティスト", "クリエイター",
    "デベロッパー", "エンジニア", "デザイナー", "プロデューサー", "ディレクター",
    "さん", "くん", "ちゃん", "さま", "どの", "じゃい", "にゃん", "わん"
]

def generate_ai_nickname(name_input, features_input, api_key_input):
    """Google Gemini AIを使ってあだ名を生成する関数"""
    
    if not api_key_input:
        return ["APIキーが入力されていません", "サイドバーからAPIキーを設定してください", ""]
    
    try:
        # Gemini APIの設定
        genai.configure(api_key=api_key_input)
        
        # 利用可能なモデルをリストアップしてデバッグ
        try:
            models = genai.list_models()
            model_names = [m.name for m in models if 'generateContent' in m.supported_generation_methods]
            st.sidebar.write(f"利用可能なモデル: {model_names}")
        except Exception as e:
            st.sidebar.write(f"モデルリスト取得エラー: {e}")
        
        # 利用可能なモデルを確認
        try:
            model = genai.GenerativeModel('models/gemini-2.5-flash')
        except:
            # フォールバックして利用可能なモデルを試す
            available_models = ['models/gemini-2.5-pro', 'models/gemini-2.0-flash', 'models/gemini-pro-latest', 'models/gemini-flash-latest']
            model_name = None
            for m in available_models:
                try:
                    model = genai.GenerativeModel(m)
                    model_name = m
                    break
                except:
                    continue
            
            if model_name is None:
                return ["利用可能なモデルが見つかりません", "APIキーを確認してください", ""]
        
        # プロンプトの作成
        prompt = f"""
以下の情報をもとに、面白くてセンスのあるあだ名を3つ考えてください。

名前: {name_input}
特徴: {features_input}

条件:
- ユニークで面白いあだ名を必ず3つ考えてください
- 日本語で回答してください
- 1行に1つのあだ名を番号付きで回答してください
- 個性が光るようなあだ名にしてください
- 覚えやすくて言いやすいものにしてください

回答形式:
1. あだ名1
2. あだ名2  
3. あだ名3

上記の形式で必ず3つのあだ名を提案してください。
"""
        
        # AIにあだ名を生成
        response = model.generate_content(prompt)
        
        # レスポンスからあだ名を抽出
        text = response.text
        lines = text.strip().split('\n')
        nicknames = []
        
        for line in lines:
            # 番号と余分な文字を削除
            nickname = line.strip()
            # 先頭の番号や記号を削除
            while nickname and (nickname[0].isdigit() or nickname[0] in ['・', ' ', '.', ')', '】', '-', '•']):
                nickname = nickname[1:].lstrip()
            # 空でない場合のみ追加
            if nickname and len(nickname) > 0 and not nickname.startswith('例:'):
                nicknames.append(nickname)
        
        # 3つに満たない場合は補完
        while len(nicknames) < 3:
            nicknames.append(f"AIあだ名{len(nicknames)+1}")
        
        return nicknames[:3]
        
    except Exception as e:
        return [f"エラーが発生しました: {str(e)}", "APIキーを確認してください", ""]

# 生成ボタン
if st.button("🤖 AIであだ名を生成！", type="primary"):
    if name and features and api_key:
        with st.spinner("AIがあだ名を考えています..."):
            # AIであだ名を生成
            nicknames = generate_ai_nickname(name, features, api_key)
            
            # 結果を表示
            st.success("🎉 AIが考えたあだ名が生成されました！")
            
            for i, nickname in enumerate(nicknames, 1):
                st.markdown(f"### {i}. {nickname}")
            
            # 風船のアニメーション
            st.balloons()
            
    elif not api_key:
        st.error("⚠️ サイドバーからAPIキーを入力してください！")
    else:
        st.warning("⚠️ 名前と特徴の両方を入力してください！")

# フッター
st.markdown("---")
st.markdown("💡 ヒント：詳細な特徴を入れるほど、個性的なあだ名が生成されます！")
st.markdown("🔑 APIキーは [Google AI Studio](https://aistudio.google.com/app/apikey) で取得できます")
