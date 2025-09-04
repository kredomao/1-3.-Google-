#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Meet API を使用してオンラインミーティングを作成・管理するスクリプト

このスクリプトでは以下の機能を提供します:
1. Google Meet ミーティングの作成
2. 参加リンクの生成
3. ミーティング情報の取得
4. ミーティングの終了

使用前に Google Cloud Console でAPIを有効化し、認証情報を設定してください。
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Google Meet API のスコープ
SCOPES = [
    'https://www.googleapis.com/auth/meetings.space.created',
    'https://www.googleapis.com/auth/meetings.space.readonly'
]

# ログの設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('google_meet_api.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class GoogleMeetAPI:
    """Google Meet API を使用してミーティングを管理するクラス"""
    
    def __init__(self, credentials_file: str = 'credentials.json', token_file: str = 'token.json'):
        """
        GoogleMeetAPI クラスの初期化
        
        Args:
            credentials_file (str): Google Cloud Console からダウンロードした認証情報ファイル
            token_file (str): アクセストークンを保存するファイル
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self) -> None:
        """Google API の認証を行う"""
        creds = None
        
        # 既存のトークンファイルがある場合は読み込む
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
        
        # 認証情報が無効または存在しない場合は再認証
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    logger.warning(f"トークンの更新に失敗しました: {e}")
                    creds = None
            
            if not creds:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(
                        f"認証情報ファイル '{self.credentials_file}' が見つかりません。"
                        "Google Cloud Console から credentials.json をダウンロードしてください。"
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES
                )
                creds = flow.run_local_server(port=0)
            
            # トークンを保存
            with open(self.token_file, 'w', encoding='utf-8') as token:
                token.write(creds.to_json())
        
        try:
            self.service = build('meet', 'v2', credentials=creds)
            logger.info("Google Meet API の認証が完了しました")
        except Exception as e:
            logger.error(f"Google Meet API サービスの構築に失敗しました: {e}")
            raise
    
    def create_meeting_space(self, display_name: Optional[str] = None) -> Dict[str, Any]:
        """
        新しいGoogle Meetミーティングスペースを作成
        
        Args:
            display_name (str, optional): ミーティングの表示名
            
        Returns:
            Dict[str, Any]: 作成されたミーティングスペースの情報
        """
        try:
            # ミーティングスペースの作成リクエスト
            meeting_space = {}
            if display_name:
                meeting_space['config'] = {'entry_point_access': 'ALL'}
                # Note: display_name は直接設定できない場合があります
            
            request = self.service.spaces().create(body=meeting_space)
            response = request.execute()
            
            logger.info(f"ミーティングスペースを作成しました: {response.get('name', 'N/A')}")
            return response
            
        except HttpError as error:
            logger.error(f"ミーティングスペースの作成に失敗しました: {error}")
            raise
        except Exception as e:
            logger.error(f"予期しないエラーが発生しました: {e}")
            raise
    
    def get_meeting_info(self, space_name: str) -> Dict[str, Any]:
        """
        ミーティングスペースの情報を取得
        
        Args:
            space_name (str): ミーティングスペースの名前 (spaces/xxx 形式)
            
        Returns:
            Dict[str, Any]: ミーティングスペースの情報
        """
        try:
            request = self.service.spaces().get(name=space_name)
            response = request.execute()
            
            logger.info(f"ミーティング情報を取得しました: {space_name}")
            return response
            
        except HttpError as error:
            logger.error(f"ミーティング情報の取得に失敗しました: {error}")
            raise
        except Exception as e:
            logger.error(f"予期しないエラーが発生しました: {e}")
            raise
    
    def end_active_conference(self, space_name: str) -> Dict[str, Any]:
        """
        アクティブな会議を終了
        
        Args:
            space_name (str): ミーティングスペースの名前 (spaces/xxx 形式)
            
        Returns:
            Dict[str, Any]: 終了処理の結果
        """
        try:
            request = self.service.spaces().endActiveConference(name=space_name)
            response = request.execute()
            
            logger.info(f"会議を終了しました: {space_name}")
            return response
            
        except HttpError as error:
            logger.error(f"会議の終了に失敗しました: {error}")
            raise
        except Exception as e:
            logger.error(f"予期しないエラーが発生しました: {e}")
            raise
    
    def extract_meeting_url(self, meeting_space: Dict[str, Any]) -> Optional[str]:
        """
        ミーティングスペース情報からMeet URLを抽出
        
        Args:
            meeting_space (Dict[str, Any]): ミーティングスペースの情報
            
        Returns:
            Optional[str]: Meet URL、見つからない場合はNone
        """
        try:
            meeting_uri = meeting_space.get('meetingUri')
            if meeting_uri:
                return meeting_uri
            
            # 代替として name から URL を構築
            space_name = meeting_space.get('name', '')
            if space_name:
                space_id = space_name.split('/')[-1]
                return f"https://meet.google.com/{space_id}"
            
            return None
            
        except Exception as e:
            logger.error(f"Meeting URLの抽出に失敗しました: {e}")
            return None
    
    def create_meeting_with_details(self, title: str = "新しいミーティング") -> Dict[str, Any]:
        """
        詳細情報付きでミーティングを作成
        
        Args:
            title (str): ミーティングのタイトル
            
        Returns:
            Dict[str, Any]: 作成されたミーティングの詳細情報
        """
        try:
            # ミーティングスペースを作成
            meeting_space = self.create_meeting_space(title)
            
            # ミーティング情報を整理
            meeting_info = {
                'title': title,
                'space_name': meeting_space.get('name'),
                'meeting_url': self.extract_meeting_url(meeting_space),
                'meeting_code': meeting_space.get('meetingCode'),
                'created_time': datetime.now().isoformat(),
                'raw_response': meeting_space
            }
            
            logger.info(f"ミーティングを作成しました: {title}")
            return meeting_info
            
        except Exception as e:
            logger.error(f"ミーティングの作成に失敗しました: {e}")
            raise


def main():
    """メイン関数 - 使用例を示す"""
    try:
        # Google Meet API クライアントを初期化
        meet_api = GoogleMeetAPI()
        
        print("=== Google Meet API デモ ===\n")
        
        # ミーティングを作成
        print("1. ミーティングを作成中...")
        meeting_info = meet_api.create_meeting_with_details("テストミーティング")
        
        print(f"✅ ミーティングが作成されました!")
        print(f"   タイトル: {meeting_info['title']}")
        print(f"   参加URL: {meeting_info['meeting_url']}")
        print(f"   ミーティングコード: {meeting_info['meeting_code']}")
        print(f"   作成時刻: {meeting_info['created_time']}")
        
        # ミーティング情報を取得
        if meeting_info['space_name']:
            print(f"\n2. ミーティング情報を取得中...")
            space_info = meet_api.get_meeting_info(meeting_info['space_name'])
            print(f"✅ ミーティング情報を取得しました")
            print(f"   スペース名: {space_info.get('name', 'N/A')}")
            print(f"   状態: {space_info.get('config', {}).get('entryPointAccess', 'N/A')}")
        
        print(f"\n🎉 デモが完了しました!")
        print(f"参加URL: {meeting_info['meeting_url']}")
        
    except FileNotFoundError as e:
        print(f"❌ エラー: {e}")
        print("\n📋 セットアップ手順:")
        print("1. Google Cloud Console で Google Meet API を有効化")
        print("2. OAuth 2.0 認証情報を作成")
        print("3. credentials.json をダウンロードしてこのディレクトリに配置")
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        logger.error(f"メイン処理でエラーが発生しました: {e}")


if __name__ == "__main__":
    main()
