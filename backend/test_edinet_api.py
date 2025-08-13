import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

EDINET_API_KEY = os.getenv("EDINET_API_KEY")
EDINET_API_BASE_URL = "https://api.edinet-fsa.go.jp/api/v2"

def get_document_list(date_str: str):
    url = f"{EDINET_API_BASE_URL}/documents.json"
    params = {
        "date": date_str,
        "type": 2, # 提出書類一覧及びメタデータを取得
        "Subscription-Key": EDINET_API_KEY
    }
    print(f"Requesting URL: {url} with params: {params}")
    response = requests.get(url, params=params)
    response.raise_for_status() # HTTPエラーがあれば例外を発生
    return response.json()

if __name__ == "__main__":
    for i in range(5): # 直近5日分をテスト
        target_date = datetime.now() - timedelta(days=i)
        date_str = target_date.strftime("%Y-%m-%d")
        print(f"\n--- Testing EDINET API for date: {date_str} ---")
        try:
            doc_list_data = get_document_list(date_str)
            results = doc_list_data.get('results', [])
            print(f"Number of documents found: {len(results)}")
            if results:
                print("Sample documents (FilerName, DocID, DocTypeCode, XBRLFlag):")
                for j, doc in enumerate(results[:10]): # 最初の10件を表示
                    print(f"  Doc {j+1}: {doc.get('filerName')}, {doc.get('docID')}, {doc.get('docTypeCode')}, {doc.get('xbrlFlag')}")
            else:
                print("No documents found for this date.")
        except requests.exceptions.RequestException as e:
            print(f"EDINET API Test Failed for {date_str}: HTTP Request Error: {e}")
        except Exception as e:
            print(f"EDINET API Test Failed for {date_str}: An unexpected error occurred: {e}")