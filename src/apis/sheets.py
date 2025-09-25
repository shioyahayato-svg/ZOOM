import os
import json # ★追加: JSON文字列をPythonの辞書に変換するために必要
import httplib2
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
# OAuth関連のインポートを削除し、サービスアカウント認証に必要なものだけを追加
from google.oauth2.service_account import Credentials as ServiceAccountCredentials

# 【重要】環境変数からJSONデータを読み込む
SERVICE_ACCOUNT_DATA = os.getenv("GOOGLE_SA_CREDENTIALS")

# Google Sheetsのスコープ
# 編集権限が必要なため、このスコープを使います
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# スプレッドシートへの書き込み処理
def write_to_sheet(data, spreadsheet_id, range_name):
    
    # --- 認証部分をサービスアカウントに完全に切り替え ---
    try:
        if not SERVICE_ACCOUNT_DATA: # 環境変数が設定されていない場合のチェック
            print("エラー: GOOGLE_SA_CREDENTIALS環境変数が設定されていません。")
            return
            
        # 1. JSON文字列をPythonの辞書（情報）に変換
        info = json.loads(SERVICE_ACCOUNT_DATA) 
        
        # 2. JSONデータ（辞書）から認証情報を読み込む
        creds = ServiceAccountCredentials.from_service_account_info(
            info, scopes=SCOPES)
    except Exception as e:
        print(f"サービスアカウントキーの読み込みに失敗しました: {e}")
        return
    # ---------------------------------------------
    
    try:
        service = build('sheets', 'v4', credentials=creds)

        values = [
            [
                data.get('meeting_start', ''),
                data.get('company_name', 'N/A'),
                data.get('meeting_summary', 'N/A'),
                data.get('conference_url', 'N/A')
            ]
        ]
        body = {
            'values': values
        }
        
        # スプレッドシートに行を追加（append）
        result = service.spreadsheets().values().append(
            spreadsheetId=spreadsheet_id, 
            range=range_name,
            valueInputOption='USER_ENTERED',
            insertDataOption='INSERT_ROWS',
            body=body
        ).execute()

        print(f"スプレッドシートに {result.get('updates').get('updatedCells')} セル書き込みました。")
    except HttpError as err:
        print(f"スプレッドシートへの書き込みに失敗しました: {err}")
    except Exception as e:
        print(f"予期せぬエラーが発生しました: {e}")