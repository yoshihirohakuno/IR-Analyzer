from sqlalchemy.orm import Session
from sqlalchemy import desc
import models

def get_financial_reports_for_company(db: Session, company_id: int, limit: int = 5):
    return db.query(models.FinancialReport).filter(models.FinancialReport.company_id == company_id).order_by(desc(models.FinancialReport.fiscal_year), desc(models.FinancialReport.period)).limit(limit).all()

def get_financial_report_by_year_and_period(db: Session, company_id: int, fiscal_year: int, period: str):
    return db.query(models.FinancialReport).filter(
        models.FinancialReport.company_id == company_id,
        models.FinancialReport.fiscal_year == fiscal_year,
        models.FinancialReport.period == period
    ).first()

def calculate_growth_rate(current_value: float, previous_value: float) -> float | None:
    if previous_value is None or previous_value == 0:
        return None
    if current_value is None:
        return None
    return (current_value - previous_value) / previous_value

def calculate_profit_margin(profit: float, sales: float) -> float | None:
    if sales is None or sales == 0:
        return None
    if profit is None:
        return None
    return profit / sales

def analyze_company_trends(db: Session, company_id: int):
    reports = get_financial_reports_for_company(db, company_id, limit=10) # 過去10期分のレポートを取得

    if not reports:
        return {"error": "No financial reports found for this company."}

    # グラフ表示に必要なデータのみを抽出して返す
    trend_data = []
    for report in reversed(reports): # 時系列順に並べ替える
        trend_data.append({
            "fiscal_year": report.fiscal_year,
            "period": report.period,
            "sales": report.sales,
            "operating_income": report.operating_income,
            "net_income": report.net_income,
        })
    return trend_data

def compare_companies_financial_data(db: Session, company_ids: list[int], fiscal_year: int, period: str = "通期"):
    comparison_results = {}
    for company_id in company_ids:
        company = db.query(models.Company).filter(models.Company.id == company_id).first()
        if not company:
            continue

        report = get_financial_report_by_year_and_period(db, company_id, fiscal_year, period)
        if report:
            comparison_results[company.name] = {
                "sales": report.sales,
                "operating_income": report.operating_income,
                "net_income": report.net_income,
                "total_assets": report.total_assets,
                "total_liabilities": report.total_liabilities,
                "total_equity": report.total_equity,
                "ordinary_income": report.ordinary_income,
                "profit_before_tax": report.profit_before_tax,
                "cf_operating": report.cf_operating,
                "cf_investing": report.cf_investing,
                "cf_financing": report.cf_financing,
            }
    return comparison_results

