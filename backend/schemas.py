from pydantic import BaseModel
from datetime import date
from typing import List

class UserBase(BaseModel):
    email: str
    name: str | None = None

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int

    class Config:
        from_attributes = True

class CompanyBase(BaseModel):
    name: str
    code: str
    category: str

class CompanyCreate(CompanyBase):
    pass

class Company(CompanyBase):
    id: int

    class Config:
        from_attributes = True

class FinancialReportBase(BaseModel):
    company_id: int
    report_type: str
    fiscal_year: int
    period: str
    report_date: date
    sales: float
    operating_income: float
    net_income: float
    total_assets: float | None = None
    total_liabilities: float | None = None
    total_equity: float | None = None
    ordinary_income: float | None = None
    profit_before_tax: float | None = None
    cf_operating: float | None = None
    cf_investing: float | None = None
    cf_financing: float | None = None
    pdf_url: str

class FinancialReportCreate(FinancialReportBase):
    pass

class FinancialReport(FinancialReportBase):
    id: int

    class Config:
        from_attributes = True

class FinancialReportWithCompany(FinancialReport):
    company: Company

    class Config:
        from_attributes = True

class CompareRequest(BaseModel):
    company_ids: List[int]
    fiscal_year: int
    period: str