from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

import crud, models, schemas, analysis
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Welcome to the IR-Analyzer API!"}

origins = [
    "http://localhost",
    "http://localhost:3000", # Reactのデフォルトポート
    "http://localhost:3001", # Reactの代替ポート
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/companies/", response_model=List[schemas.Company])
def read_companies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    companies = db.query(models.Company).offset(skip).limit(limit).all()
    return companies

@app.get("/companies/{company_id}", response_model=schemas.Company)
def read_company(company_id: int, db: Session = Depends(get_db)):
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return company

@app.get("/companies/by_category/{category}", response_model=List[schemas.Company])
def read_companies_by_category(category: str, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    companies = db.query(models.Company).filter(models.Company.category == category).offset(skip).limit(limit).all()
    return companies

@app.get("/companies/{company_id}/financial_reports/", response_model=List[schemas.FinancialReport])
def read_financial_reports_for_company(
    company_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    reports = db.query(models.FinancialReport).filter(models.FinancialReport.company_id == company_id).offset(skip).limit(limit).all()
    if not reports:
        raise HTTPException(status_code=404, detail="Financial reports not found for this company.")
    return reports

@app.get("/companies/{company_id}/financial_trends/")
def get_company_financial_trends(company_id: int, db: Session = Depends(get_db)):
    trends = analysis.analyze_company_trends(db, company_id)
    if "error" in trends:
        raise HTTPException(status_code=404, detail=trends["error"])
    return trends

@app.post("/companies/compare_financial_data/")
def compare_financial_data(
    request: schemas.CompareRequest, db: Session = Depends(get_db)
):
    comparison_results = analysis.compare_companies_financial_data(db, request.company_ids, request.fiscal_year, request.period)
    if not comparison_results:
        raise HTTPException(status_code=404, detail="No comparable data found for the given criteria.")
    return comparison_results
