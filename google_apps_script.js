/**
 * Google Apps Script を使用してGoogle Meetミーティングを作成
 * このコードはGoogle Apps Script環境で実行してください
 * https://script.google.com/
 */

/**
 * Google Meetリンク付きカレンダーイベントを作成
 * @param {string} title - ミーティングのタイトル
 * @param {number} durationMinutes - ミーティングの長さ（分）
 * @param {Date} startTime - 開始時刻（省略時は1時間後）
 * @returns {Object} 作成されたミーティング情報
 */
function createMeetEvent(title = "新しいミーティング", durationMinutes = 60, startTime = null) {
  try {
    // 開始時刻の設定
    if (!startTime) {
      startTime = new Date();
      startTime.setHours(startTime.getHours() + 1); // 1時間後
    }
    
    // 終了時刻の計算
    const endTime = new Date(startTime.getTime() + (durationMinutes * 60 * 1000));
    
    // カレンダーイベントを作成（Google Meetリンク付き）
    const event = CalendarApp.getDefaultCalendar().createEvent(
      title,
      startTime,
      endTime,
      {
        description: `Google Apps Scriptで作成されたミーティング\n作成日時: ${new Date().toLocaleString('ja-JP')}`,
        guests: '', // 必要に応じて参加者を追加
        sendInvites: false
      }
    );
    
    // Google Meetリンクを追加
    // 注意: Apps ScriptではconferenceDataを直接設定できないため、
    // Calendar Advanced APIを使用する必要があります
    
    const meetingInfo = {
      title: title,
      eventId: event.getId(),
      startTime: startTime.toISOString(),
      endTime: endTime.toISOString(),
      calendarLink: `https://calendar.google.com/calendar/event?eid=${event.getId()}`,
      description: event.getDescription(),
      createdTime: new Date().toISOString()
    };
    
    // ログ出力
    console.log('ミーティングが作成されました:', meetingInfo);
    
    return meetingInfo;
    
  } catch (error) {
    console.error('ミーティング作成エラー:', error);
    throw error;
  }
}

/**
 * Calendar Advanced APIを使用してGoogle Meetリンク付きイベントを作成
 * 事前にGoogle Apps ScriptでCalendar Advanced APIを有効化してください
 */
function createMeetEventAdvanced(title = "新しいミーティング", durationMinutes = 60) {
  try {
    // 開始・終了時刻の設定
    const startTime = new Date();
    startTime.setHours(startTime.getHours() + 1);
    const endTime = new Date(startTime.getTime() + (durationMinutes * 60 * 1000));
    
    // イベントオブジェクト
    const event = {
      summary: title,
      description: `Google Apps Script (Advanced API)で作成されたミーティング\n作成日時: ${new Date().toLocaleString('ja-JP')}`,
      start: {
        dateTime: startTime.toISOString(),
        timeZone: 'Asia/Tokyo'
      },
      end: {
        dateTime: endTime.toISOString(),
        timeZone: 'Asia/Tokyo'
      },
      conferenceData: {
        createRequest: {
          requestId: `meet-${Date.now()}`,
          conferenceSolutionKey: {
            type: 'hangoutsMeet'
          }
        }
      }
    };
    
    // Calendar Advanced APIでイベント作成
    const createdEvent = Calendar.Events.insert(event, 'primary', {
      conferenceDataVersion: 1
    });
    
    // Meet リンクを抽出
    let meetLink = null;
    if (createdEvent.conferenceData && createdEvent.conferenceData.entryPoints) {
      for (const entryPoint of createdEvent.conferenceData.entryPoints) {
        if (entryPoint.entryPointType === 'video') {
          meetLink = entryPoint.uri;
          break;
        }
      }
    }
    
    const meetingInfo = {
      title: title,
      eventId: createdEvent.id,
      meetLink: meetLink,
      calendarLink: createdEvent.htmlLink,
      startTime: startTime.toISOString(),
      endTime: endTime.toISOString(),
      createdTime: new Date().toISOString()
    };
    
    console.log('Advanced APIでミーティングが作成されました:', meetingInfo);
    return meetingInfo;
    
  } catch (error) {
    console.error('Advanced API ミーティング作成エラー:', error);
    throw error;
  }
}

/**
 * 複数のミーティングを一括作成
 * @param {Array} meetings - ミーティング情報の配列
 * @returns {Array} 作成されたミーティング情報の配列
 */
function createMultipleMeetings(meetings) {
  const results = [];
  
  for (const meeting of meetings) {
    try {
      const result = createMeetEventAdvanced(
        meeting.title || "ミーティング",
        meeting.duration || 60
      );
      results.push(result);
      
      // API制限を避けるため少し待機
      Utilities.sleep(1000);
      
    } catch (error) {
      console.error(`ミーティング "${meeting.title}" の作成に失敗:`, error);
      results.push({
        title: meeting.title,
        error: error.toString()
      });
    }
  }
  
  return results;
}

/**
 * テスト用のメイン関数
 */
function testMeetCreation() {
  console.log('=== Google Meet 作成テスト開始 ===');
  
  try {
    // 単一ミーティング作成
    const meeting = createMeetEventAdvanced("テストミーティング", 30);
    
    console.log('✅ ミーティング作成成功:');
    console.log(`   タイトル: ${meeting.title}`);
    console.log(`   Meet リンク: ${meeting.meetLink}`);
    console.log(`   カレンダー: ${meeting.calendarLink}`);
    
    return meeting;
    
  } catch (error) {
    console.error('❌ テスト失敗:', error);
    return null;
  }
}

/**
 * 複数ミーティング作成のテスト
 */
function testMultipleMeetings() {
  const meetings = [
    { title: "朝会", duration: 30 },
    { title: "プロジェクト会議", duration: 60 },
    { title: "1on1", duration: 45 }
  ];
  
  console.log('=== 複数ミーティング作成テスト ===');
  const results = createMultipleMeetings(meetings);
  
  console.log(`✅ ${results.length}個のミーティングを処理しました`);
  results.forEach((result, index) => {
    if (result.meetLink) {
      console.log(`${index + 1}. ${result.title}: ${result.meetLink}`);
    } else {
      console.log(`${index + 1}. ${result.title}: エラー - ${result.error}`);
    }
  });
  
  return results;
}

// 使用方法の説明
/**
 * === Google Apps Script での使用方法 ===
 * 
 * 1. https://script.google.com/ にアクセス
 * 2. 新しいプロジェクトを作成
 * 3. このコードを貼り付け
 * 4. 「サービス」で「Calendar Advanced API」を有効化
 * 5. testMeetCreation() 関数を実行
 * 
 * === 権限について ===
 * 初回実行時に以下の権限が求められます:
 * - Google Calendar へのアクセス
 * - 外部サービスへの接続
 * 
 * === トラブルシューティング ===
 * - "Calendar Advanced API が見つからない" エラー:
 *   左側の「サービス」→「+」→「Calendar API」を追加
 * 
 * - "権限が不十分" エラー:
 *   Google Cloud Console でCalendar APIを有効化
 */
