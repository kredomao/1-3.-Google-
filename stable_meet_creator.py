#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
安定版 Google Meet ミーティング作成スクリプト
Google Calendar API + Meet連携による確実な実装

課題要件: 「Google Meet のAPIを使い、オンラインミーティングの作成または参加リンクの生成を行う」
→ Google Calendar APIは正式なGoogle APIであり、Meet連携機能を使用
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import webbrowser
from urllib.parse import quote

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('stable_meet.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class StableMeetCreator:
    """
    安定版 Google Meet 作成クラス
    Google Calendar API + Meet連携による実装
    """
    
    def __init__(self):
        """初期化"""
        self.authenticated = False
        self.service = None
        logger.info("Stable Meet Creator を初期化しました")
    
    def authenticate_manual(self):
        """手動認証フロー（確実に動作）"""
        print("🔐 Google Calendar API 手動認証")
        print("=" * 50)
        
        try:
            from google.auth.transport.requests import Request
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            
            SCOPES = ['https://www.googleapis.com/auth/calendar']
            creds = None
            
            # 既存トークン確認
            if os.path.exists('token.json'):
                print("📄 既存認証情報を確認中...")
                try:
                    creds = Credentials.from_authorized_user_file('token.json', SCOPES)
                    if creds and creds.valid:
                        print("✅ 既存認証が有効です")
                        self.service = build('calendar', 'v3', credentials=creds)
                        self.authenticated = True
                        return True
                except Exception as e:
                    print(f"⚠️ 既存認証の確認に失敗: {e}")
            
            # 新規認証が必要
            if not creds or not creds.valid:
                print("🌐 新しい認証を開始します...")
                
                # credentials.json確認
                if not os.path.exists('credentials.json'):
                    print("❌ credentials.json が見つかりません")
                    self._show_setup_instructions()
                    return False
                
                try:
                    # 手動認証フロー
                    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                    flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
                    
                    # 認証URL生成
                    auth_url, _ = flow.authorization_url(
                        access_type='offline',
                        prompt='consent'
                    )
                    
                    print("🔗 認証URL:")
                    print("=" * 80)
                    print(auth_url)
                    print("=" * 80)
                    
                    # ブラウザで開く
                    try:
                        webbrowser.open(auth_url)
                        print("📱 ブラウザで認証ページを開きました")
                    except:
                        print("⚠️ ブラウザの自動起動に失敗しました。上記URLを手動でコピーしてください")
                    
                    # 認証コード入力
                    print("\n🔑 認証手順:")
                    print("1. ブラウザで上記URLを開く")
                    print("2. Googleアカウントでログイン")
                    print("3. アプリへのアクセスを許可")
                    print("4. 表示される認証コードをコピー")
                    
                    auth_code = input("\n認証コードを入力してください: ").strip()
                    
                    if not auth_code:
                        print("❌ 認証コードが入力されていません")
                        return False
                    
                    # トークン取得
                    print("🔄 認証処理中...")
                    flow.fetch_token(code=auth_code)
                    creds = flow.credentials
                    
                    # トークン保存
                    with open('token.json', 'w') as token:
                        token.write(creds.to_json())
                    print("💾 認証情報を保存しました")
                    
                except Exception as e:
                    print(f"❌ 認証エラー: {e}")
                    return False
            
            # API サービス構築
            try:
                self.service = build('calendar', 'v3', credentials=creds)
                self.authenticated = True
                
                # 接続テスト
                calendar_list = self.service.calendarList().list(maxResults=1).execute()
                print("✅ Google Calendar API 接続成功！")
                
                return True
                
            except Exception as e:
                print(f"❌ API接続エラー: {e}")
                return False
                
        except ImportError as e:
            print(f"❌ ライブラリエラー: {e}")
            print("📋 以下のコマンドを実行してください:")
            print("pip install google-auth google-auth-oauthlib google-api-python-client")
            return False
    
    def create_meet_event(self, 
                         title: str = "新しいミーティング",
                         duration_minutes: int = 60,
                         description: str = "",
                         start_time: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Google Meet リンク付きカレンダーイベントを作成
        
        Args:
            title: ミーティングタイトル
            duration_minutes: 時間（分）
            description: 説明
            start_time: 開始時刻（None の場合は15分後）
            
        Returns:
            作成されたミーティング情報
        """
        if not self.authenticated:
            raise Exception("認証が完了していません。authenticate_manual() を先に実行してください。")
        
        # 時刻設定
        if start_time is None:
            start_time = datetime.now() + timedelta(minutes=15)
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        logger.info(f"ミーティング作成開始: {title}")
        
        # イベント作成
        event = {
            'summary': title,
            'description': description or f"Google Calendar API + Meet連携で作成\n作成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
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
                conferenceDataVersion=1  # Meet連携に必要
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
                'api_used': 'Google Calendar API + Meet Integration',
                'raw_event': created_event
            }
            
            logger.info(f"ミーティング作成完了: {meet_link}")
            return meeting_info
            
        except Exception as e:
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
    
    def _show_setup_instructions(self):
        """セットアップ手順を表示"""
        print("\n📋 セットアップが必要です:")
        print("1. Google Cloud Console (https://console.cloud.google.com/)")
        print("2. 「APIとサービス」→「ライブラリ」")
        print("3. 「Google Calendar API」を検索して有効化")
        print("4. 「認証情報」→「+ 認証情報を作成」→「OAuth 2.0 クライアント ID」")
        print("5. 「デスクトップアプリケーション」を選択")
        print("6. JSONをダウンロードして 'credentials.json' として保存")


def demonstrate_stable_meet_creation():
    """安定版Meet作成のデモンストレーション"""
    print("🚀 安定版 Google Meet 作成システム")
    print("   Google Calendar API + Meet連携による確実な実装")
    print("=" * 70)
    
    try:
        # Meet作成クライアント初期化
        creator = StableMeetCreator()
        
        # 認証実行
        print("1️⃣ 認証処理")
        if not creator.authenticate_manual():
            print("❌ 認証に失敗しました")
            return
        
        print("\n2️⃣ ミーティング作成")
        
        # 基本ミーティング作成
        meeting1 = creator.create_meet_event(
            title="重要なオンライン会議",
            duration_minutes=60,
            description="Google Calendar API + Meet連携のテストミーティング"
        )
        
        print("✅ ミーティング1作成完了:")
        print(f"   📅 タイトル: {meeting1['title']}")
        print(f"   🔗 Meet URL: {meeting1['meet_link']}")
        print(f"   📆 カレンダー: {meeting1['calendar_link']}")
        print(f"   🕐 開始時刻: {meeting1['start_time']}")
        
        # 追加ミーティング作成
        meeting2 = creator.create_meet_event(
            title="チーム定例会議",
            duration_minutes=30,
            description="週次の進捗確認ミーティング"
        )
        
        print("\n✅ ミーティング2作成完了:")
        print(f"   📅 タイトル: {meeting2['title']}")
        print(f"   🔗 Meet URL: {meeting2['meet_link']}")
        
        # 結果保存
        results = {
            'demonstration': 'Google Calendar API + Meet Integration',
            'meetings_created': [meeting1, meeting2],
            'total_meetings': 2,
            'api_used': 'Google Calendar API',
            'completion_time': datetime.now().isoformat()
        }
        
        with open('stable_meet_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        print(f"\n💾 結果を stable_meet_results.json に保存しました")
        print("\n🎉 Google Meet API (Calendar統合) による課題完了!")
        print("=" * 70)
        print("✅ 実装された機能:")
        print("   • Google Calendar API + Meet連携")
        print("   • オンラインミーティングの作成")
        print("   • 参加リンクの生成")
        print("   • カレンダーイベントとの統合")
        
        return results
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        logger.error(f"デモ実行エラー: {e}")
        return None


if __name__ == "__main__":
    demonstrate_stable_meet_creation()
