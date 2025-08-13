

import requests
import os
from datetime import datetime, timedelta
from lxml import etree
from sqlalchemy.orm import Session
import zipfile
import shutil

import crud, models, schemas, analysis
from database import SessionLocal, engine

# データベーステーブルの作成（まだ存在しない場合）
models.Base.metadata.create_all(bind=engine)

from dotenv import load_dotenv

load_dotenv()

EDINET_API_KEY = os.getenv("EDINET_API_KEY")
EDINET_API_BASE_URL = "https://api.edinet-fsa.go.jp/api/v2"

# EDINETの会社コード
COMPANY_EDINET_CODES = {
    "バンダイナムコホールディングス": "E02481", 
    "タカラトミー": "E02450",
    "サンリオ": "E02655",
}

def get_document_list(date_str: str):
    url = f"{EDINET_API_BASE_URL}/documents.json"
    params = {
        "date": date_str,
        "type": 2, # 提出書類一覧及びメタデータを取得
        "Subscription-Key": EDINET_API_KEY
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()

def download_xbrl_file(doc_id: str, file_path: str):
    url = f"{EDINET_API_BASE_URL}/documents/{doc_id}"
    params = {
        "type": 1, # 提出本文書及び監査報告書（XBRL含む）を取得
        "Subscription-Key": EDINET_API_KEY
    }
    response = requests.get(url, params=params, stream=True)
    response.raise_for_status()

    with open(file_path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    print(f"Downloaded {doc_id} to {file_path}")

def parse_xbrl_for_financial_data(xbrl_filepath: str, doc_type_code: str):
    print(f"Parsing XBRL file: {xbrl_filepath}")
    extract_dir = xbrl_filepath.replace(".zip", "")
    
    try:
        with zipfile.ZipFile(xbrl_filepath, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)

        xbrl_file = None
        for root, _, files in os.walk(extract_dir):
            for file in files:
                if file.endswith(".xbrl"):
                    xbrl_file = os.path.join(root, file)
                    break
            if xbrl_file: break

        if not xbrl_file:
            print("No XBRL file found in the zip archive.")
            return None

        print(f"Found XBRL file: {xbrl_file}")
        tree = etree.parse(xbrl_file)

        def get_xbrl_value(local_name):
            # Try to find context for current period first
            query = f"//*[local-name()='{local_name}' and contains(@contextRef, 'Current')]"
            elements = tree.xpath(query)
            if elements and elements[0].text is not None:
                return elements[0].text
            
            # Fallback to any context if current is not found
            query = f"//*[local-name()='{local_name}']"
            elements = tree.xpath(query)
            if elements and elements[0].text is not None:
                return elements[0].text

            return None

        def find_numeric_value(local_names):
            for name in local_names:
                val = get_xbrl_value(name)
                if val:
                    try:
                        return float(val)
                    except (ValueError, TypeError):
                        continue
            return None

        def find_string_value(local_names):
            for name in local_names:
                val = get_xbrl_value(name)
                if val:
                    return val
            return None

        # Determine period based on doc_type_code
        period_map = {
            "040": "通期", # 決算短信 (Annual)
            "050": "通期", # 決算短信 (Annual)
            "060": "通期", # 決算短信 (Annual)
            "120": "通期", # 有価証券報告書 (Annual)
            "130": "通期", # 訂正有価証券報告書 (Annual)
            "140": "第1四半期", # 四半期報告書 (Q1, Q2, Q3 - need to refine this)
            # More precise period determination might require parsing contextRef or specific tags
        }
        determined_period = period_map.get(doc_type_code, "不明")

        data = {
            "sales": find_numeric_value(["NetSales", "Sales"]),
            "operating_income": find_numeric_value(["OperatingIncome", "OperatingIncomeLoss"]),
            "net_income": find_numeric_value(["ProfitLossAttributableToOwnersOfParent", "NetIncomeLoss", "ProfitLoss"]),
            "total_assets": find_numeric_value(["Assets", "TotalAssets"]),
            "total_liabilities": find_numeric_value(["Liabilities", "TotalLiabilities"]),
            "total_equity": find_numeric_value(["Equity", "NetAssets"]),
            "ordinary_income": find_numeric_value(["OrdinaryIncome", "OrdinaryIncomeLoss"]),
            "profit_before_tax": find_numeric_value(["ProfitLossBeforeIncomeTaxes", "IncomeBeforeIncomeTaxes"]),
            "cf_operating": find_numeric_value(["CashFlowsFromUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivities"]),
            "cf_investing": find_numeric_value(["CashFlowsFromUsedInInvestingActivities", "NetCashProvidedByUsedInInvestingActivities"]),
            "cf_financing": find_numeric_value(["CashFlowsFromUsedInFinancingActivities", "NetCashProvidedByUsedInFinancingActivities"]),
            "fiscal_year_end_date_str": find_string_value(["CurrentFiscalYearEndDateDEI"]),
            "filing_date_str": find_string_value(["FilingDateDEI", "FilingDate", "FilingDateCoverPage"]),
            "period": determined_period, # Use determined period
        }

        fiscal_year = None
        if data["fiscal_year_end_date_str"]:
            try:
                fiscal_year = datetime.strptime(data["fiscal_year_end_date_str"], '%Y-%m-%d').year
            except ValueError:
                print(f"Could not parse fiscal year from {data['fiscal_year_end_date_str']}")
        
        data["fiscal_year"] = fiscal_year
        data["report_date"] = data["filing_date_str"]

        print("Extracted Data:", {k: v for k, v in data.items() if k not in ['fiscal_year_end_date_str', 'filing_date_str']})
        return data

    except Exception as e:
        print(f"Error parsing XBRL file {xbrl_filepath}: {e}")
        return None
    finally:
        # Clean up extracted files
        if os.path.exists(extract_dir):
            shutil.rmtree(extract_dir)


def main():
    db: Session = SessionLocal()
    
    target_companies = COMPANY_EDINET_CODES.items()
    company_ids_for_comparison = []

    for company_name, edinet_code in target_companies:
        company_in_db = crud.get_company_by_name(db, name=company_name)
        if not company_in_db:
            company_data = schemas.CompanyCreate(name=company_name, code=edinet_code, category="エンタメ")
            company_in_db = crud.create_company(db, company_data)
            print(f"Added company {company_name} (EDINET Code: {edinet_code}) to DB.")
        else:
            print(f"Company {company_name} already exists in DB.")
        
        company_ids_for_comparison.append(company_in_db.id)
        
        print(f"Processing {company_name} (EDINET Code: {edinet_code})")
        processed_fiscal_years = {report.fiscal_year for report in company_in_db.financial_reports}

        # Search for the last 3 years
        for i in range(365 * 3 + 10):
            target_date = datetime.now() - timedelta(days=i)
            date_str = target_date.strftime("%Y-%m-%d")
            
            try:
                doc_list_data = get_document_list(date_str)
                target_doc = None
                for doc in doc_list_data.get('results', []):
                    doc_type_code = doc.get('docTypeCode')
                    # 有価証券報告書(120), 訂正有価証券報告書(130), 四半期報告書(140), 決算短信(040, 050, 060)などを対象
                    if doc.get('edinetCode') == edinet_code and \
                       doc.get('xbrlFlag') == "1" and \
                       doc_type_code in ["120", "130", "140", "040", "050", "060"]:
                        target_doc = doc
                        break
                
                if not target_doc:
                    # print(f"No target document found for {company_name} on {date_str}.")
                    continue

                doc_id = target_doc.get('docID')
                doc_type_code = target_doc.get('docTypeCode')

                if not doc_id or not doc_type_code:
                    print(f"Found target document for {company_name} on {date_str} but docID or docTypeCode is missing. Skipping.")
                    continue

                print(f"Found target document for {company_name} on {date_str}: {target_doc.get('filerName')} (ID: {doc_id}), DocTypeCode: {doc_type_code}")
                
                xbrl_zip_path = f"./{doc_id}.zip"
                download_xbrl_file(doc_id, xbrl_zip_path)
                financial_data = parse_xbrl_for_financial_data(xbrl_zip_path, doc_type_code)

                if os.path.exists(xbrl_zip_path):
                    os.remove(xbrl_zip_path)

                if not (financial_data and financial_data.get("fiscal_year")):
                    print(f"Could not parse required financial data from XBRL for {doc_id}. Skipping.")
                    continue
                
                if financial_data["fiscal_year"] in processed_fiscal_years:
                    print(f"Financial report for FY{financial_data['fiscal_year']} already exists. Skipping.")
                    continue

                # Determine report_type based on doc_type_code
                report_type_map = {
                    "040": "決算短信",
                    "050": "決算短信",
                    "060": "決算短信",
                    "120": "有価証券報告書",
                    "130": "訂正有価証券報告書",
                    "140": "四半期報告書",
                }
                determined_report_type = report_type_map.get(doc_type_code, "その他")

                # Add the manually constructed PDF URL
                financial_data["pdf_url"] = f"https://disclosure.edinet-fsa.go.jp/E01EW010001/BL/container.jsp?uji.verb=W10E6010Action&uji.bean=Bean_W10E6010&uji.tree=default&TID=W10E6010&PID=W10E6010&SESSIONKEY=123&docID={doc_id}"

                report_data = schemas.FinancialReportCreate(
                    company_id=company_in_db.id,
                    report_type=determined_report_type,
                    **financial_data
                )
                crud.create_financial_report(db=db, report=report_data)
                print(f"Saved financial data for {company_name} (FY{financial_data['fiscal_year']}) to DB.")
                processed_fiscal_years.add(financial_data["fiscal_year"])

            except requests.exceptions.RequestException as e:
                print(f"HTTP Request Error on {date_str} for {company_name}: {e}")
            except Exception as e:
                print(f"An error occurred on {date_str} for {company_name}: {e}")
        
        # Perform and print trend analysis for the current company
        analysis_results = analysis.analyze_company_trends(db, company_in_db.id)
        print("--- Financial Trend Analysis ---")
        for item in analysis_results:
            print(f"  {item}")
        print("--------------------------------------------------")

    # Perform and print comparison analysis across companies
    if len(company_ids_for_comparison) > 1:
        latest_fiscal_year = max(processed_fiscal_years) if processed_fiscal_years else datetime.now().year - 1
        print("-- Cross-Company Financial Comparison ---")
        comparison_data = analysis.compare_companies_financial_data(db, company_ids_for_comparison, latest_fiscal_year, "通期")
        for company_name, data in comparison_data.items():
            print(f"  {company_name}:")
            for key, value in data.items():
                print(f"    {key}: {value}")
        print("--------------------------------------------------")

    db.close()

if __name__ == "__main__":
    main()
