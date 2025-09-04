# Google Meet API ミーティング作成スクリプト

このプロジェクトは、Google Meet APIを使用してオンラインミーティングの作成と参加リンクの生成を行うPythonスクリプトです。

## 機能

- ✅ Google Meet ミーティングスペースの作成
- ✅ 参加リンクの自動生成
- ✅ ミーティング情報の取得
- ✅ アクティブな会議の終了
- ✅ エラーハンドリングとログ機能
- ✅ 日本語対応

## 必要な環境

- Python 3.7 以上
- Google Cloud Platform アカウント
- Google Meet API の有効化

## セットアップ手順

### 1. Google Cloud Console の設定

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成するか、既存のプロジェクトを選択
3. **APIとサービス** → **ライブラリ** に移動
4. "Google Meet API" を検索して有効化
5. **APIとサービス** → **認証情報** に移動
6. **認証情報を作成** → **OAuth 2.0 クライアント ID** を選択
7. アプリケーションの種類として **デスクトップアプリケーション** を選択
8. 作成後、JSONファイルをダウンロード
9. ダウンロードしたファイルを `credentials.json` としてプロジェクトディレクトリに配置

### 2. Pythonライブラリのインストール

```bash
pip install -r requirements.txt
```

### 3. 初回認証

スクリプトを初回実行時に、ブラウザが開いてGoogleアカウントでの認証が求められます。
認証が完了すると、`token.json` ファイルが自動作成され、以降の実行では自動認証されます。

## 使用方法

### 基本的な使用方法

```bash
python google_meet_api.py
```

### プログラムからの使用

```python
from google_meet_api import GoogleMeetAPI

# API クライアントを初期化
meet_api = GoogleMeetAPI()

# ミーティングを作成
meeting_info = meet_api.create_meeting_with_details("重要な会議")

print(f"参加URL: {meeting_info['meeting_url']}")
print(f"ミーティングコード: {meeting_info['meeting_code']}")
```

### 詳細な使用例

```python
from google_meet_api import GoogleMeetAPI

def create_team_meeting():
    """チームミーティングを作成する例"""
    try:
        # API クライアントを初期化
        meet_api = GoogleMeetAPI()
        
        # ミーティングを作成
        meeting_info = meet_api.create_meeting_with_details("チーム定例会議")
        
        # 結果を表示
        print("=== ミーティング作成完了 ===")
        print(f"タイトル: {meeting_info['title']}")
        print(f"参加URL: {meeting_info['meeting_url']}")
        print(f"ミーティングコード: {meeting_info['meeting_code']}")
        
        # ミーティング情報を取得
        if meeting_info['space_name']:
            space_info = meet_api.get_meeting_info(meeting_info['space_name'])
            print(f"スペース名: {space_info.get('name')}")
        
        return meeting_info
        
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        return None

if __name__ == "__main__":
    create_team_meeting()
```

## API クラスの主要メソッド

### `GoogleMeetAPI`

#### `__init__(credentials_file, token_file)`
- API クライアントを初期化します
- `credentials_file`: Google Cloud Console からダウンロードした認証情報ファイル（デフォルト: `credentials.json`）
- `token_file`: アクセストークンを保存するファイル（デフォルト: `token.json`）

#### `create_meeting_with_details(title)`
- 新しいミーティングを作成します
- `title`: ミーティングのタイトル
- **戻り値**: ミーティング情報の辞書

#### `create_meeting_space(display_name)`
- ミーティングスペースを作成します
- `display_name`: ミーティングの表示名（オプション）
- **戻り値**: Google Meet API のレスポンス

#### `get_meeting_info(space_name)`
- ミーティングスペースの情報を取得します
- `space_name`: スペース名（`spaces/xxx` 形式）
- **戻り値**: ミーティングスペース情報

#### `end_active_conference(space_name)`
- アクティブな会議を終了します
- `space_name`: スペース名（`spaces/xxx` 形式）
- **戻り値**: 終了処理の結果

## ファイル構成

```
Google Meet課題/
├── google_meet_api.py      # メインスクリプト
├── requirements.txt        # 依存ライブラリ
├── README.md              # このファイル
├── credentials.json       # Google Cloud認証情報（要作成）
├── token.json            # アクセストークン（自動生成）
└── google_meet_api.log   # ログファイル（自動生成）
```

## ログ機能

スクリプトは実行ログを以下の場所に出力します：
- コンソール出力
- `google_meet_api.log` ファイル

ログレベルは INFO に設定されており、API の呼び出し状況やエラー情報が記録されます。

## トラブルシューティング

### よくあるエラーと対処法

#### `FileNotFoundError: 認証情報ファイル 'credentials.json' が見つかりません`
- Google Cloud Console から OAuth 2.0 認証情報をダウンロードし、`credentials.json` として保存してください

#### `HttpError 403: Access Not Configured`
- Google Cloud Console で Google Meet API が有効化されていない可能性があります
- API ライブラリで "Google Meet API" を検索して有効化してください

#### `HttpError 403: The request is missing a valid API key`
- OAuth 2.0 認証が正しく設定されていない可能性があります
- `token.json` を削除して再認証を試してください

#### `RefreshError: The credentials do not contain the necessary fields`
- トークンの有効期限が切れている可能性があります
- `token.json` を削除して再認証してください

### ログの確認

詳細なエラー情報は `google_meet_api.log` ファイルで確認できます：

```bash
tail -f google_meet_api.log
```

## 注意事項

1. **認証情報の管理**: `credentials.json` と `token.json` には機密情報が含まれているため、バージョン管理システムにコミットしないでください

2. **API制限**: Google Meet API には使用制限があります。大量のリクエストを送信する場合は、適切な間隔を設けてください

3. **スコープ**: このスクリプトは以下のスコープを使用します：
   - `https://www.googleapis.com/auth/meetings.space.created`
   - `https://www.googleapis.com/auth/meetings.space.readonly`

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。

## サポート

問題が発生した場合は、以下を確認してください：
1. Python と依存ライブラリのバージョン
2. Google Cloud Console での API 設定
3. 認証情報ファイルの配置
4. ログファイルのエラーメッセージ
