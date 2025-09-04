#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Google Meet API スクリプトの使用例

このファイルでは、google_meet_api.py の様々な使用パターンを示します。
"""

from google_meet_api import GoogleMeetAPI
from datetime import datetime, timedelta
import json


def example_1_basic_meeting():
    """基本的なミーティング作成の例"""
    print("=== 例1: 基本的なミーティング作成 ===")
    
    try:
        # API クライアントを初期化
        meet_api = GoogleMeetAPI()
        
        # シンプルなミーティングを作成
        meeting_info = meet_api.create_meeting_with_details("基本的な会議")
        
        print(f"✅ ミーティングが作成されました!")
        print(f"   タイトル: {meeting_info['title']}")
        print(f"   参加URL: {meeting_info['meeting_url']}")
        print(f"   ミーティングコード: {meeting_info['meeting_code']}")
        
        return meeting_info
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return None


def example_2_team_meeting():
    """チーム定例会議の作成例"""
    print("\n=== 例2: チーム定例会議の作成 ===")
    
    try:
        meet_api = GoogleMeetAPI()
        
        # 現在の日時を取得
        now = datetime.now()
        meeting_title = f"チーム定例会議 - {now.strftime('%Y年%m月%d日')}"
        
        # ミーティングを作成
        meeting_info = meet_api.create_meeting_with_details(meeting_title)
        
        print(f"✅ チーム会議が作成されました!")
        print(f"   タイトル: {meeting_info['title']}")
        print(f"   参加URL: {meeting_info['meeting_url']}")
        print(f"   作成時刻: {meeting_info['created_time']}")
        
        # ミーティング情報をファイルに保存
        with open(f"meeting_{now.strftime('%Y%m%d_%H%M%S')}.json", 'w', encoding='utf-8') as f:
            json.dump(meeting_info, f, ensure_ascii=False, indent=2)
        
        print(f"   📄 ミーティング情報を保存しました")
        
        return meeting_info
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return None


def example_3_multiple_meetings():
    """複数のミーティングを作成する例"""
    print("\n=== 例3: 複数のミーティング作成 ===")
    
    meeting_titles = [
        "プロジェクト進捗会議",
        "技術レビュー会議",
        "クライアント打ち合わせ"
    ]
    
    created_meetings = []
    
    try:
        meet_api = GoogleMeetAPI()
        
        for i, title in enumerate(meeting_titles, 1):
            print(f"   {i}. {title} を作成中...")
            meeting_info = meet_api.create_meeting_with_details(title)
            created_meetings.append(meeting_info)
            print(f"      ✅ 作成完了: {meeting_info['meeting_url']}")
        
        print(f"\n🎉 {len(created_meetings)}個のミーティングを作成しました!")
        
        # 作成したミーティングの一覧を表示
        print("\n📋 作成されたミーティング一覧:")
        for i, meeting in enumerate(created_meetings, 1):
            print(f"   {i}. {meeting['title']}")
            print(f"      URL: {meeting['meeting_url']}")
            print(f"      コード: {meeting['meeting_code']}")
        
        return created_meetings
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return []


def example_4_meeting_management():
    """ミーティングの管理機能の例"""
    print("\n=== 例4: ミーティング管理機能 ===")
    
    try:
        meet_api = GoogleMeetAPI()
        
        # ミーティングを作成
        print("1. ミーティングを作成中...")
        meeting_info = meet_api.create_meeting_with_details("管理機能テスト会議")
        space_name = meeting_info['space_name']
        
        print(f"   ✅ ミーティング作成: {meeting_info['meeting_url']}")
        
        # ミーティング情報を取得
        print("2. ミーティング情報を取得中...")
        space_info = meet_api.get_meeting_info(space_name)
        
        print(f"   ✅ 情報取得完了:")
        print(f"      スペース名: {space_info.get('name', 'N/A')}")
        print(f"      設定: {space_info.get('config', {})}")
        
        # 注意: 実際の会議を終了する場合は慎重に行ってください
        print("3. 会議終了機能について:")
        print("   ⚠️  end_active_conference() は実際に進行中の会議を終了します")
        print("   ⚠️  テスト目的では実行しないことを推奨します")
        
        return meeting_info
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return None


def example_5_error_handling():
    """エラーハンドリングの例"""
    print("\n=== 例5: エラーハンドリング ===")
    
    try:
        # 存在しない認証情報ファイルを指定してエラーを発生させる
        print("1. 無効な認証情報でのテスト...")
        try:
            meet_api = GoogleMeetAPI(credentials_file='nonexistent.json')
        except FileNotFoundError as e:
            print(f"   ✅ 期待されたエラーをキャッチ: {e}")
        
        # 正常な API クライアントを作成
        print("2. 正常な API クライアントを作成...")
        meet_api = GoogleMeetAPI()
        print("   ✅ API クライアント作成成功")
        
        # 無効なスペース名での情報取得テスト
        print("3. 無効なスペース名でのテスト...")
        try:
            meet_api.get_meeting_info('spaces/invalid-space-id')
        except Exception as e:
            print(f"   ✅ 期待されたエラーをキャッチ: {type(e).__name__}")
        
        print("   ✅ エラーハンドリングテスト完了")
        
    except Exception as e:
        print(f"❌ 予期しないエラー: {e}")


def save_meeting_info_to_file(meeting_info, filename=None):
    """ミーティング情報をファイルに保存するユーティリティ関数"""
    if not filename:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"meeting_info_{timestamp}.json"
    
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(meeting_info, f, ensure_ascii=False, indent=2)
        print(f"📄 ミーティング情報を {filename} に保存しました")
        return filename
    except Exception as e:
        print(f"❌ ファイル保存エラー: {e}")
        return None


def print_meeting_summary(meetings):
    """ミーティング一覧のサマリーを表示するユーティリティ関数"""
    if not meetings:
        print("📝 作成されたミーティングはありません")
        return
    
    print(f"\n📋 ミーティングサマリー ({len(meetings)}個)")
    print("=" * 50)
    
    for i, meeting in enumerate(meetings, 1):
        print(f"{i}. {meeting.get('title', 'タイトルなし')}")
        print(f"   URL: {meeting.get('meeting_url', 'N/A')}")
        print(f"   コード: {meeting.get('meeting_code', 'N/A')}")
        print(f"   作成時刻: {meeting.get('created_time', 'N/A')}")
        print()


def main():
    """すべての使用例を実行するメイン関数"""
    print("🚀 Google Meet API 使用例デモを開始します\n")
    
    all_meetings = []
    
    # 例1: 基本的なミーティング作成
    meeting1 = example_1_basic_meeting()
    if meeting1:
        all_meetings.append(meeting1)
    
    # 例2: チーム定例会議
    meeting2 = example_2_team_meeting()
    if meeting2:
        all_meetings.append(meeting2)
    
    # 例3: 複数ミーティング作成
    meetings3 = example_3_multiple_meetings()
    all_meetings.extend(meetings3)
    
    # 例4: ミーティング管理
    meeting4 = example_4_meeting_management()
    if meeting4:
        all_meetings.append(meeting4)
    
    # 例5: エラーハンドリング
    example_5_error_handling()
    
    # 最終サマリー
    print("\n" + "=" * 60)
    print("🎉 すべての使用例が完了しました!")
    print_meeting_summary(all_meetings)
    
    # 全ミーティング情報を保存
    if all_meetings:
        save_meeting_info_to_file(all_meetings, "all_meetings_summary.json")
    
    print("\n💡 ヒント:")
    print("- 作成されたミーティングURLをブックマークに保存してください")
    print("- ログファイル 'google_meet_api.log' で詳細な実行状況を確認できます")
    print("- 不要になったミーティングは適切に終了してください")


if __name__ == "__main__":
    main()
