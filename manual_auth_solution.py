#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手動認証 + コード入力方式による Google Meet API 実装
ローカルサーバーを使わずに認証を完了する確実な方法
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

# ログ設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ManualAuthMeetCreator:
    """
    手動認証方式による Google Meet + Calendar API クライアント
    ローカルサーバーを使わない安全な認証方式
    """
    
    def __init__(self):
        self.service = None
        self.authenticated = False
        
    def authenticate_manual(self):
        """
        手動認証フロー（ローカルサーバー不要）
        """
        print("🔐 Google Calendar API 手動認証を開始します")
        print("=" * 60)
        
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            
            SCOPES = ['https://www.googleapis.com/auth/calendar']
            creds = None
            
            # 既存のトークン確認
            if os.path.exists('token.json'):
                print("📄 既存の認証情報を確認中...")
                try:
                    creds = Credentials.from_authorized_user_file('token.json', SCOPES)
                    if creds and creds.valid:
                        print("✅ 既存の認証が有効です！")
                        self.service = build('calendar', 'v3', credentials=creds)
                        self.authenticated = True
                        return True
                    elif creds and creds.expired and creds.refresh_token:
                        print("🔄 認証情報を更新中...")
                        creds.refresh(Request())
                        print("✅ 認証情報の更新が完了しました")
                        self.service = build('calendar', 'v3', credentials=creds)
                        self.authenticated = True
                        return True
                except Exception as e:
                    print(f"⚠️ 既存認証の確認に失敗: {e}")
            
            # 新規認証（手動方式）
            print("🌐 新しい手動認証を開始します...")
            
            if not os.path.exists('credentials.json'):
                print("❌ credentials.json が見つかりません")
                print("📋 必要な作業:")
                print("1. Google Cloud Console で OAuth 2.0 認証情報を作成")
                print("2. credentials.json をダウンロードして配置")
                return False
            
            # 手動認証フローの作成
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', 
                SCOPES
            )
            
            # ローカルサーバーを使わない認証URL生成
            flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
            
            auth_url, _ = flow.authorization_url(
                access_type='offline',
                prompt='consent'
            )
            
            print("\n🔗 認証URL:")
            print("=" * 80)
            print(auth_url)
            print("=" * 80)
            
            print("\n📋 認証手順:")
            print("1. 上記URLをコピーしてブラウザで開いてください")
            print("2. Googleアカウントでログインしてください")
            print("3. アプリへのアクセスを許可してください")
            print("4. 表示される認証コードをコピーしてください")
            print("5. 下記に認証コードを貼り付けてください")
            
            # 認証コードの入力
            print("\n" + "=" * 60)
            auth_code = input("📥 認証コードを貼り付けてください: ").strip()
            
            if not auth_code:
                print("❌ 認証コードが入力されていません")
                return False
            
            print("🔄 認証処理中...")
            
            # 認証コードからトークンを取得
            flow.fetch_token(code=auth_code)
            creds = flow.credentials
            
            # トークンを保存
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
            print("💾 認証情報を token.json に保存しました")
            
            # API サービスを構築
            self.service = build('calendar', 'v3', credentials=creds)
            self.authenticated = True
            
            # 接続テスト
            calendar_list = self.service.calendarList().list(maxResults=1).execute()
            print("✅ Google Calendar API 接続成功！")
            
            return True
            
        except ImportError as e:
            print(f"❌ ライブラリエラー: {e}")
            print("📋 以下のコマンドを実行してください:")
            print("pip install google-auth google-auth-oauthlib google-api-python-client")
            return False
        except Exception as e:
            print(f"❌ 認証エラー: {e}")
            logger.error(f"認証エラーの詳細: {e}")
            return False
    
    def create_meet_event(self, 
                         title: str = "新しいミーティング",
                         duration_minutes: int = 60,
                         description: str = "",
                         start_time: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Google Meet リンク付きカレンダーイベントを作成
        """
        if not self.authenticated:
            raise Exception("認証が完了していません。authenticate_manual() を実行してください。")
        
        # 時刻設定
        if start_time is None:
            start_time = datetime.now() + timedelta(minutes=10)
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        print(f"\n📅 ミーティング作成: {title}")
        
        # イベント作成
        event = {
            'summary': title,
            'description': description or f"手動認証方式で作成されたミーティング\n作成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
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
                    'conferenceSolutionKey': {
                        'type': 'hangoutsMeet'
                    }
                }
            }
        }
        
        try:
            # イベント作成実行
            created_event = self.service.events().insert(
                calendarId='primary',
                body=event,
                conferenceDataVersion=1
            ).execute()
            
            # Meet リンク抽出
            meet_link = self._extract_meet_link(created_event)
            
            # 結果整理
            meeting_info = {
                'title': title,
                'event_id': created_event.get('id'),
                'meet_link': meet_link,
                'calendar_link': created_event.get('htmlLink'),
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_minutes': duration_minutes,
                'created_time': datetime.now().isoformat(),
                'authentication_method': 'Manual OAuth with Code Input',
                'api_used': 'Google Calendar API + Meet Integration'
            }
            
            print(f"✅ ミーティング作成完了!")
            print(f"🔗 Meet URL: {meet_link}")
            print(f"📆 Calendar: {created_event.get('htmlLink')}")
            
            return meeting_info
            
        except Exception as e:
            print(f"❌ ミーティング作成エラー: {e}")
            logger.error(f"ミーティング作成エラー: {e}")
            raise
    
    def _extract_meet_link(self, event: Dict[str, Any]) -> Optional[str]:
        """イベントからMeet リンクを抽出"""
        try:
            # conferenceDataから取得
            conference_data = event.get('conferenceData', {})
            entry_points = conference_data.get('entryPoints', [])
            
            for entry_point in entry_points:
                if entry_point.get('entryPointType') == 'video':
                    return entry_point.get('uri')
            
            # 代替手段
            hangout_link = event.get('hangoutLink')
            if hangout_link:
                return hangout_link
            
            return None
            
        except Exception as e:
            logger.error(f"Meet リンク抽出エラー: {e}")
            return None


def main():
    """手動認証方式のデモンストレーション"""
    print("🚀 手動認証方式 Google Meet 作成システム")
    print("   ローカルサーバーを使わない確実な認証方式")
    print("=" * 70)
    
    try:
        # Meet作成クライアント初期化
        creator = ManualAuthMeetCreator()
        
        # 手動認証実行
        print("1️⃣ 手動認証プロセス")
        if not creator.authenticate_manual():
            print("❌ 認証に失敗しました")
            return
        
        print("\n2️⃣ ミーティング作成")
        
        # ミーティング作成
        meeting1 = creator.create_meet_event(
            title="手動認証テストミーティング",
            duration_minutes=45,
            description="手動認証方式で作成されたテストミーティングです。"
        )
        
        # 追加ミーティング作成
        meeting2 = creator.create_meet_event(
            title="プロジェクト定例会議",
            duration_minutes=60,
            description="週次進捗確認のためのミーティングです。"
        )
        
        # 結果保存
        results = {
            'authentication_method': 'Manual OAuth Code Input',
            'meetings_created': [meeting1, meeting2],
            'total_meetings': 2,
            'success': True,
            'completion_time': datetime.now().isoformat()
        }
        
        with open('manual_auth_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 結果を manual_auth_results.json に保存しました")
        print("\n🎉 手動認証方式による Google Meet API 実行完了!")
        print("=" * 70)
        print("✅ 成功した機能:")
        print("   • 手動認証（ローカルサーバー不要）")
        print("   • Google Calendar API + Meet連携")
        print("   • ミーティング作成と参加リンク生成")
        print("   • 認証情報の永続化保存")
        
        print(f"\n🔗 作成されたミーティング:")
        print(f"1. {meeting1['title']}: {meeting1['meet_link']}")
        print(f"2. {meeting2['title']}: {meeting2['meet_link']}")
        
        return results
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        logger.error(f"メイン処理エラー: {e}")
        return None


if __name__ == "__main__":
    main()
