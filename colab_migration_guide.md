# Google Colab 移行ガイド

## 🎯 なぜGoogle Colabなのか

### ✅ Colabの利点
- **認証が自動処理**: `auth.authenticate_user()` で即座に完了
- **Google APIとの相性抜群**: 同じGoogle環境で実行
- **環境制約なし**: ブラウザベースで制限が少ない
- **無料で利用可能**: Googleアカウントがあれば即利用

### ❌ 現在の環境の問題
- ローカルサーバー起動の制約
- ブラウザ連携の制限
- OAuth認証フローの複雑性

## 📋 移行手順

### Step 1: Google Colab にアクセス
1. https://colab.research.google.com/ を開く
2. Googleアカウントでログイン
3. 「新しいノートブック」を作成

### Step 2: ファイルのアップロード
以下のファイルをColabにアップロード:
- `credentials.json` (Google Cloud Consoleからダウンロードしたもの)
- 必要に応じて他のPythonファイル

### Step 3: Colab用コードの実行
```python
# Google Colab での認証（一瞬で完了）
from google.colab import auth
auth.authenticate_user()

# 必要なライブラリのインストール
!pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib

# Google Meet API の実行
# （ここに実際のコードを記述）
```

### Step 4: 実行とテスト
- 認証が瞬時に完了
- Google Meet API が正常に動作
- 結果をダウンロード可能

## 🚀 Colab用のサンプルコード

```python
# === Google Colab 用 Google Meet API 実装 ===

# 1. 認証
from google.colab import auth
auth.authenticate_user()

# 2. ライブラリインストール
!pip install google-api-python-client

# 3. Google Meet ミーティング作成
from googleapiclient.discovery import build
from datetime import datetime, timedelta
import json

def create_meet_event_colab():
    service = build('calendar', 'v3')
    
    start_time = datetime.now() + timedelta(minutes=10)
    end_time = start_time + timedelta(hours=1)
    
    event = {
        'summary': 'Colab で作成したミーティング',
        'start': {
            'dateTime': start_time.isoformat(),
            'timeZone': 'Asia/Tokyo',
        },
        'end': {
            'dateTime': end_time.isoformat(),
            'timeZone': 'Asia/Tokyo',
        },
        'conferenceData': {
            'createRequest': {
                'requestId': f"meet-{int(datetime.now().timestamp())}",
                'conferenceSolutionKey': {'type': 'hangoutsMeet'}
            }
        }
    }
    
    created_event = service.events().insert(
        calendarId='primary',
        body=event,
        conferenceDataVersion=1
    ).execute()
    
    # Meet リンクを抽出
    conference_data = created_event.get('conferenceData', {})
    entry_points = conference_data.get('entryPoints', [])
    
    meet_link = None
    for entry_point in entry_points:
        if entry_point.get('entryPointType') == 'video':
            meet_link = entry_point.get('uri')
            break
    
    print(f"✅ ミーティング作成完了!")
    print(f"🔗 Meet URL: {meet_link}")
    print(f"📆 Calendar: {created_event.get('htmlLink')}")
    
    return {
        'meet_link': meet_link,
        'calendar_link': created_event.get('htmlLink'),
        'event_id': created_event.get('id')
    }

# 実行
result = create_meet_event_colab()
```

## 💡 移行の利点

| 項目 | 現在の環境 | Google Colab |
|------|------------|--------------|
| 認証時間 | 無限待機 | 数秒で完了 |
| 環境制約 | 多数あり | ほぼなし |
| 実行成功率 | 低 | 高 |
| セットアップ | 複雑 | 簡単 |

## 🎯 推奨アクション

1. **Google Colab** (https://colab.research.google.com/) にアクセス
2. **新しいノートブック**を作成
3. **認証コード**を実行
4. **Meet API**を実行

これで確実に動作するはずです！
