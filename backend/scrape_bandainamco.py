
import datetime
import re
from sqlalchemy.orm import Session
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import crud, models, schemas
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

def scrape_financial_data_with_selenium():
    url = "https://www.bandainamco.co.jp/ir/financial/index.html"

    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    driver = None
    try:
        driver = webdriver.Chrome(options=chrome_options)
        driver.get(url)

        wait = WebDriverWait(driver, 15)
        wait.until(EC.frame_to_be_available_and_switch_to_it((By.ID, "p1001_iframe")))
        print("Switched to iframe 'p1001_iframe'.")

        html_content = driver.page_source
        soup = BeautifulSoup(html_content, "html.parser")

        sales = None
        operating_income = None
        net_income = None
        fiscal_year = None

        financial_table = soup.find('table', class_='tc_table')

        if financial_table:
            print("Found financial table in the iframe.")
            
            header_row = financial_table.find('thead').find('tr')
            header_cells = header_row.find_all('th')
            if len(header_cells) > 2:
                year_header_text = header_cells[-2].get_text(strip=True)
                match = re.search(r'(\d{4})年', year_header_text)
                if match:
                    fiscal_year = int(match.group(1))
                    print(f"Extracted fiscal year: {fiscal_year}")

            for row in financial_table.find('tbody').find_all('tr'):
                header = row.find('th')
                data_cells = row.find_all('td')

                if header and len(data_cells) > 2:
                    item_name = header.get_text(strip=True)
                    # sp-yeartextクラスを持つspanタグを削除してからテキストを取得
                    cell_to_process = data_cells[-2]
                    if cell_to_process.find('span', class_='sp-yeartext'):
                        cell_to_process.find('span', class_='sp-yeartext').decompose()
                    value_str = cell_to_process.get_text(strip=True)
                    value_str = value_str.replace('百万円', '').replace(',', '')
                    
                    try:
                        value = float(value_str)
                        print(f"  Found: {item_name}: {value}")
                        if "売上高" in item_name:
                            sales = value
                        elif "営業利益" in item_name:
                            operating_income = value
                        elif "親会社株主に帰属する当期純利益" in item_name:
                            net_income = value
                    except (ValueError, IndexError):
                        print(f"  Could not convert value for {item_name}: {value_str}")
                        continue
        else:
            print("Financial table not found in the iframe.")

        if all([sales is not None, operating_income is not None, net_income is not None, fiscal_year is not None]):
            return {
                "sales": sales,
                "operating_income": operating_income,
                "net_income": net_income,
                "fiscal_year": fiscal_year
            }
        else:
            return None

    except Exception as e:
        print(f"Error during scraping: {e}")
        return None
    finally:
        if driver:
            driver.quit()

def main():
    db: Session = SessionLocal()
    scraped_data = scrape_financial_data_with_selenium()

    if scraped_data:
        company_name = "バンダイナムコホールディングス"
        # 会社名で会社情報を取得
        company = crud.get_company_by_name(db, name=company_name)
        if not company:
            print(f"Company '{company_name}' not found in the database.")
            # 必要に応じて会社を新規登録する処理をここに追加
            return

        report_data = schemas.FinancialReportCreate(
            company_id=company.id, # 会社IDを設定
            report_type="業績・財務情報",
            fiscal_year=scraped_data["fiscal_year"],
            period="通期",
            report_date=datetime.date.today().isoformat(), # 日付を文字列に変換
            sales=scraped_data["sales"],
            operating_income=scraped_data["operating_income"],
            net_income=scraped_data["net_income"],
            pdf_url="https://www.bandainamco.co.jp/ir/financial/index.html"
        )
        crud.create_financial_report(db=db, report=report_data)
        print(f"Saved financial data for {company_name} (FY{report_data.fiscal_year}) to DB.")
    else:
        print("Could not scrape all financial data for バンダイナムコホールディングス.")

if __name__ == "__main__":
    main()