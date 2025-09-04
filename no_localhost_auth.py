#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
localhost不要の認証方式
ERR_CONNECTION_REFUSED問題を回避
"""

def generate_manual_auth_url():
    """手動認証URLを生成（localhost不使用）"""
    print("🔐 手動認証URL生成中...")
    print("=" * 60)
    
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        import os
        
        # credentials.json確認
        if not os.path.exists('credentials.json'):
            print("❌ credentials.json が見つかりません")
            return None
        
        print("✅ credentials.json を確認しました")
        
        # OAuth フロー作成（localhost不使用）
        SCOPES = ['https://www.googleapis.com/auth/calendar']
        flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
        
        # 重要：localhostを使わないリダイレクトURI
        flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
        
        # 認証URL生成
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            prompt='consent'
        )
        
        print("✅ 認証URL生成完了（localhost不使用）")
        print()
        print("🔗 手動認証URL:")
        print("=" * 80)
        print(auth_url)
        print("=" * 80)
        print()
        print("📋 認証手順:")
        print("1. 上記URLをコピーしてブラウザで開く")
        print("2. Googleアカウントでログイン")  
        print("3. アプリへのアクセスを許可")
        print("4. 表示される認証コードをコピー")
        print("5. このスクリプトに戻って認証コードを入力")
        print()
        
        # 認証コード入力
        auth_code = input("📥 認証コードを入力してください: ").strip()
        
        if not auth_code:
            print("❌ 認証コードが入力されていません")
            return None
        
        print("🔄 認証処理中...")
        
        # 認証コードでトークン取得
        flow.fetch_token(code=auth_code)
        creds = flow.credentials
        
        # トークン保存
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
        
        print("✅ 認証完了！token.jsonを保存しました")
        
        # Calendar API接続テスト
        from googleapiclient.discovery import build
        service = build('calendar', 'v3', credentials=creds)
        
        calendar_list = service.calendarList().list(maxResults=1).execute()
        print("✅ Google Calendar API 接続成功！")
        
        return creds
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return None

def create_meet_with_manual_auth():
    """手動認証でMeetミーティングを作成"""
    print("🚀 手動認証方式でGoogle Meet作成")
    print("=" * 60)
    
    # 手動認証実行
    creds = generate_manual_auth_url()
    
    if not creds:
        print("❌ 認証に失敗しました")
        return
    
    try:
        from googleapiclient.discovery import build
        from datetime import datetime, timedelta
        
        service = build('calendar', 'v3', credentials=creds)
        
        # ミーティングイベント作成
        start_time = datetime.now() + timedelta(minutes=10)
        end_time = start_time + timedelta(hours=1)
        
        event = {
            'summary': '手動認証で作成したミーティング',
            'description': 'localhost問題を回避した認証方式で作成',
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
        
        # Meet リンク抽出
        conference_data = created_event.get('conferenceData', {})
        entry_points = conference_data.get('entryPoints', [])
        
        meet_link = None
        for entry_point in entry_points:
            if entry_point.get('entryPointType') == 'video':
                meet_link = entry_point.get('uri')
                break
        
        print("\n🎉 ミーティング作成成功！")
        print("=" * 60)
        print(f"📅 タイトル: {event['summary']}")
        print(f"🔗 Meet URL: {meet_link}")
        print(f"📆 Calendar: {created_event.get('htmlLink')}")
        print(f"🕐 開始時刻: {start_time.strftime('%Y-%m-%d %H:%M')}")
        print("=" * 60)
        
        # 結果保存
        import json
        result = {
            'title': event['summary'],
            'meet_link': meet_link,
            'calendar_link': created_event.get('htmlLink'),
            'start_time': start_time.isoformat(),
            'authentication_method': 'Manual OAuth (no localhost)',
            'success': True
        }
        
        with open('manual_meet_result.json', 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        
        print("💾 結果を manual_meet_result.json に保存しました")
        print("\n🎯 Google Meet API 課題完了！")
        
    except Exception as e:
        print(f"❌ ミーティング作成エラー: {e}")

if __name__ == "__main__":
    create_meet_with_manual_auth()
