import sys
sys.path.append('/Users/yoshihirohakuno/IR-Analyzer/backend/venv/lib/python3.11/site-packages')

from database import SessionLocal
from models import Company, FinancialReport

def verify_data():
    db = SessionLocal()
    try:
        print("--- Companies ---")
        companies = db.query(Company).all()
        if not companies:
            print("No companies found in the database.")
        for company in companies:
            print(f"ID: {company.id}, Name: {company.name}, Code: {company.code}, Category: {company.category}")

        print("\n--- Financial Reports ---")
        reports = db.query(FinancialReport).all()
        if not reports:
            print("No financial reports found in the database.")
        for report in reports:
            print(f"ID: {report.id}, Company ID: {report.company_id}, Report Type: {report.report_type}, Fiscal Year: {report.fiscal_year}, Sales: {report.sales}, Operating Income: {report.operating_income}, Net Income: {report.net_income}")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    verify_data()
