from sqlalchemy.orm import Session
import models
import schemas

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(email=user.email, name=user.name)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_company_by_edinet_code(db: Session, edinet_code: str):
    return db.query(models.Company).filter(models.Company.code == edinet_code).first()

def get_company_by_name(db: Session, name: str):
    return db.query(models.Company).filter(models.Company.name == name).first()


def create_company(db: Session, company: schemas.CompanyCreate):
    db_company = models.Company(**company.dict())
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company

def create_financial_report(db: Session, report: schemas.FinancialReportCreate):
    db_report = models.FinancialReport(**report.dict())
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report

def get_financial_report_by_unique_keys(
    db: Session,
    company_id: int,
    fiscal_year: int,
    period: str,
    report_type: str
):
    return (
        db.query(models.FinancialReport)
        .filter(
            models.FinancialReport.company_id == company_id,
            models.FinancialReport.fiscal_year == fiscal_year,
            models.FinancialReport.period == period,
            models.FinancialReport.report_type == report_type,
        )
        .first()
    )

