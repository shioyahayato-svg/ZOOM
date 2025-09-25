import os.path
import base64
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import datetime

# APIのスコープ
SCOPES = ['https://www.googleapis.com/auth/gmail.compose', 'https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/calendar.readonly']

# Gmailサービス取得
def get_gmail_service():
    """Shows basic usage of the Gmail API.
    Lists the user's Gmail labels.
    """
    creds = None
    # 認証情報ファイル（token.json）のチェック
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    # 認証情報がなければログイン処理
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # 認証情報を保存
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    
    return build('gmail', 'v1', credentials=creds)

# メール作成・送信処理
def send_email_with_sheet_link(data, to_email, spreadsheet_id):
    """
    Creates and sends an email with the details of the business meeting and a link to the spreadsheet.
    """
    service = get_gmail_service()

    # 今日の日付を取得
    today_date = datetime.date.today().strftime('%Y/%m/%d')
    
    # 会社名と会議時間を取得
    company_name = data.get('company_name', '不明な会社')
    meeting_start = data.get('meeting_start')
    meeting_end = data.get('meeting_end')
    
    # 会議時間を整形
    if meeting_start and meeting_end:
        start_time_str = datetime.datetime.fromisoformat(meeting_start).strftime('%H:%M')
        end_time_str = datetime.datetime.fromisoformat(meeting_end).strftime('%H:%M')
        time_range = f"{start_time_str}～{end_time_str}"
    else:
        time_range = "時間未定"
    
    # 会議のURLを取得
    conference_url = data.get('conference_url', 'URLなし')

    # 件名と本文を作成
    subject = f"{company_name} {time_range} {today_date}"
    body_text = (
        f"会社名: {company_name}\n"
        f"日程: {today_date}\n"
        f"時間: {time_range}\n"
        f"会議のURL: {conference_url}\n"
        f"スプレッドシートのURL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}"
    )

    message = MIMEText(body_text)
    message['to'] = to_email
    message['subject'] = subject

    try:
        # メールを送信
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        sent_message = service.users().messages().send(
            userId="me",
            body={'raw': raw_message}
        ).execute()
        print(f"メッセージID: {sent_message['id']} でメールを送信しました。")
    except Exception as e:
        print(f"メール送信に失敗しました: {e}")
