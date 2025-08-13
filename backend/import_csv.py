import sys
sys.path.append('/Users/yoshihirohakuno/IR-Analyzer/backend/venv/lib/python3.11/site-packages')

import pandas as pd
from sqlalchemy.orm import Session
from datetime import date

import crud, schemas, models
from database import SessionLocal, engine

# データベーステーブルの作成（まだ存在しない場合）
models.Base.metadata.create_all(bind=engine)

def import_financial_data_from_csv(csv_filepath: str):
    db: Session = SessionLocal()
    try:
        df = pd.read_csv(csv_filepath)

        for index, row in df.iterrows():
            company_name = row['company_name']
            
            # 会社が既に存在するか確認
            company = crud.get_company_by_name(db, name=company_name)
            
            # 会社が存在しない場合は新規作成
            if not company:
                print(f"Company '{company_name}' not found, creating new entry.")
                # CSVにEDINETコードがないため、ダミーコードや社名から生成したコードを使う
                # ここでは例として社名から一部を抜粋
                dummy_code = f"DUMMY_{company_name[:4]}"
                company_schema = schemas.CompanyCreate(name=company_name, code=dummy_code, category="エンタメ") # categoryを追加
                company = crud.create_company(db=db, company=company_schema)
                print(f"Created company: {company.name} with ID: {company.id}")

            # 財務レポートのスキーマを作成
            report_data = schemas.FinancialReportCreate(
                company_id=company.id, # 取得したCompany IDを使用
                report_type=row['report_type'],
                fiscal_year=int(row['fiscal_year']),
                period=row['period'],
                report_date=str(row['report_date']),
                sales=float(row['sales']),
                operating_income=float(row['operating_income']),
                net_income=float(row['net_income']),
                pdf_url=row['pdf_url']
            )
            
            # 財務レポートをデータベースに作成
            crud.create_financial_report(db=db, report=report_data)
            print(f"  - Imported financial report for {company_name} for FY{row['fiscal_year']}")

        print("CSV data import finished.")

    except Exception as e:
        print(f"Error during CSV import: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    # ここにCSVファイルのパスを指定
    csv_file = "financial_data.csv"
    import_financial_data_from_csv(csv_file)