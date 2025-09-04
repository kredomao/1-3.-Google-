#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
シンプルな認証URL表示テスト
URLが正しく表示されるかを確認
"""

def test_url_display():
    """認証URL表示のテスト"""
    print("🔍 認証URL表示テスト")
    print("=" * 50)
    
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        
        # credentials.json の確認
        import os
        if not os.path.exists('credentials.json'):
            print("❌ credentials.json が見つかりません")
            return False
        
        print("✅ credentials.json を確認しました")
        
        # OAuth フローの作成
        SCOPES = ['https://www.googleapis.com/auth/calendar']
        flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
        flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
        
        print("✅ OAuth フローを作成しました")
        
        # 認証URLの生成
        auth_url, _ = flow.authorization_url(
            access_type='offline',
            prompt='consent'
        )
        
        print("✅ 認証URLを生成しました")
        print()
        print("🔗 認証URL:")
        print("=" * 80)
        print(auth_url)
        print("=" * 80)
        print()
        print("📋 次の手順:")
        print("1. 上記URLをコピーしてブラウザで開く")
        print("2. Googleアカウントでログイン")
        print("3. アプリへのアクセスを許可")
        print("4. 表示される認証コードをメモ")
        
        return True
        
    except Exception as e:
        print(f"❌ エラー: {e}")
        return False

if __name__ == "__main__":
    test_url_display()
