import os
from dotenv import load_dotenv
import google.generativeai as genai
from apis import calendar, sheets, gmail
import datetime

load_dotenv()

def get_gemini_info(company_name):
    """
    Gemini APIを呼び出して企業情報を取得する。
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("エラー: API キーが設定されていません。")
        return "情報なし"
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-1.5-flash')
    prompt = f"{company_name} について、簡単な企業情報と事業内容を日本語で簡潔に教えてください。"
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Gemini API 呼び出し中にエラーが発生しました: {e}")
        return "情報なし"

def main():
    # Googleカレンダーから今日の予定を取得
    events = calendar.get_calendar_events()
    
    if not events:
        print("今日は商談の予定がありません。")
        return

    # すべての予定をループして処理する
    for event in events:
        company_name = event['summary']
        
        # 会議の開始時刻と終了時刻を取得
        meeting_start = event['start'].get('dateTime', event['start'].get('date'))
        meeting_end = event['end'].get('dateTime', event['end'].get('date'))

        # Google MeetのURLを取得
        conference_url = None
        if 'conferenceData' in event and 'entryPoints' in event['conferenceData']:
            for entry_point in event['conferenceData']['entryPoints']:
                if entry_point['entryPointType'] == 'video':
                    conference_url = entry_point['uri']
                    break
        
        # Gemini API を使って企業情報を取得
        info_from_gemini = get_gemini_info(company_name)

        search_data = {
            'company_name': company_name,
            'info': info_from_gemini,
            'meeting_start': meeting_start,
            'meeting_end': meeting_end,
            'conference_url': conference_url
        }

        # スプレッドシートに情報を書き出す
        spreadsheet_id = '1mOFFiFQ23b-OTRUStG6GyPmVASV9OUyaJW9IEGjH1VI' # ご自身のスプレッドシートIDに変更
        sheet_name = 'シート1'
        sheets.write_to_sheet(search_data, spreadsheet_id, sheet_name)

        # Gmailでメールを送信
        to_email = 'shioyahayato@gmail.com' # ご自身のメールアドレスに変更
        # 正しい引数を渡すように修正
        gmail.send_email_with_sheet_link(search_data, to_email, spreadsheet_id)

if __name__ == '__main__':
    main()