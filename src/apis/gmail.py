# --- 修正後のインポート ---
import os.path
import base64
from email.mime.text import MIMEText
# OAuth関連のインポートを削除し、サービスアカウント認証に必要なものだけを残す
from google.oauth2.service_account import Credentials as ServiceAccountCredentials
from googleapiclient.discovery import build
import datetime

# 【重要】キーファイル名を指定
SERVICE_ACCOUNT_FILE = 'service_account_key.json' 

# APIのスコープ
SCOPES = ['https://www.googleapis.com/auth/gmail.compose', 'https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/calendar.readonly']

# Gmailサービス取得
def get_gmail_service():
    """
    サービスアカウントでGmail APIサービスを構築
    """
    # --- 認証部分をサービスアカウントに完全に切り替え ---
    try:
        # キーファイルから認証情報を読み込む
        creds = ServiceAccountCredentials.from_json_keyfile_name(
            SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    except Exception as e:
        print(f"サービスアカウントキーの読み込みに失敗しました。ファイル名を確認してください: {e}")
        return None
    
    # Gmailサービスを構築
    return build('gmail', 'v1', credentials=creds)

# メール作成・送信処理
def send_email_with_sheet_link(data, to_email, spreadsheet_id):
    """
    Creates and sends an email with the details of the business meeting and a link to the spreadsheet.
    """
    # サービス取得は修正後のget_gmail_service()を使用
    service = get_gmail_service()
    if not service:
        print("Gmailサービスが利用できません。メール送信をスキップします。")
        return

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