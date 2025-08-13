import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
from lxml import etree
import zipfile
import shutil

load_dotenv()

EDINET_API_KEY = os.getenv("EDINET_API_KEY")
EDINET_API_BASE_URL = "https://api.edinet-fsa.go.jp/api/v2"

def get_document_list(date_str: str):
    url = f"{EDINET_API_BASE_URL}/documents.json"
    params = {
        "date": date_str,
        "type": 2,
        "Subscription-Key": EDINET_API_KEY
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()

def download_xbrl_file(doc_id: str, file_path: str):
    url = f"{EDINET_API_BASE_URL}/documents/{doc_id}"
    params = {
        "type": 1,
        "Subscription-Key": EDINET_API_KEY
    }
    response = requests.get(url, params=params, stream=True)
    response.raise_for_status()

    with open(file_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"Downloaded {doc_id} to {file_path}")

def parse_xbrl_for_financial_data(xbrl_filepath: str):
    print(f"Parsing XBRL file: {xbrl_filepath}")

    extract_dir = xbrl_filepath.replace(".zip", "")
    # 既存の抽出ディレクトリがあれば削除
    if os.path.exists(extract_dir):
        shutil.rmtree(extract_dir)
    os.makedirs(extract_dir, exist_ok=True)

    with zipfile.ZipFile(xbrl_filepath, 'r') as zip_ref:
        zip_ref.extractall(extract_dir)

    xbrl_file = None
    for root, _, files in os.walk(extract_dir):
        for file in files:
            if file.endswith(".xbrl"):
                xbrl_file = os.path.join(root, file)
                break
        if xbrl_file: break

    if xbrl_file:
        print(f"Found XBRL file: {xbrl_file}")
        try:
            tree = etree.parse(xbrl_file)

            def get_xbrl_value(local_name):
                query = f"//*[local-name()='{local_name}' and contains(@contextRef, 'Current')]"
                elements = tree.xpath(query)
                if elements and elements[0].text is not None:
                    return elements[0].text
                
                query = f"//*[local-name()='{local_name}']"
                elements = tree.xpath(query)
                if elements and elements[0].text is not None:
                    return elements[0].text

                return None

            sales = get_xbrl_value("NetSales") or get_xbrl_value("Sales")
            operating_income = get_xbrl_value("OperatingIncome") or get_xbrl_value("OperatingIncomeLoss")
            net_income = get_xbrl_value("ProfitLossAttributableToOwnersOfParent") or get_xbrl_value("NetIncomeLoss") or get_xbrl_value("ProfitLoss")

            fiscal_year_end_date_str = get_xbrl_value("CurrentFiscalYearEndDateDEI")
            fiscal_year = None
            if fiscal_year_end_date_str:
                try:
                    fiscal_year = datetime.strptime(fiscal_year_end_date_str, '%Y-%m-%d').year
                except ValueError:
                    print(f"Could not parse fiscal year from {fiscal_year_end_date_str}")

            print(f"  - sales: {sales}")
            print(f"  - operating_income: {operating_income}")
            print(f"  - net_income: {net_income}")
            print(f"  - fiscal_year: {fiscal_year}")

            return {
                "sales": float(sales) if sales else None,
                "operating_income": float(operating_income) if operating_income else None,
                "net_income": float(net_income) if net_income else None,
                "fiscal_year": fiscal_year
            }

        except Exception as e:
            print(f"Error parsing XBRL file: {e}")
            return {"sales": None, "operating_income": None, "net_income": None, "fiscal_year": None}
    else:
        print("No XBRL file found in the zip archive.")
        return {"sales": None, "operating_income": None, "net_income": None, "fiscal_year": None}

if __name__ == "__main__":
    found_doc = False
    for i in range(5): # 直近5日分をテスト
        target_date = datetime.now() - timedelta(days=i)
        date_str = target_date.strftime("%Y-%m-%d")
        print(f"\n--- Searching for ANY suitable XBRL document for date: {date_str} ---")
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