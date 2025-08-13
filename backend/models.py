from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    code = Column(String, unique=True, index=True)
    category = Column(String)

    financial_reports = relationship("FinancialReport", back_populates="company")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String)

class FinancialReport(Base):
    __tablename__ = "financial_reports"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    report_type = Column(String)
    fiscal_year = Column(Integer)
    period = Column(String)
    report_date = Column(Date)
    sales = Column(Float)
    operating_income = Column(Float)
    net_income = Column(Float)
    total_assets = Column(Float)
    total_liabilities = Column(Float)
    total_equity = Column(Float)
    ordinary_income = Column(Float)
    profit_before_tax = Column(Float)
    cf_operating = Column(Float)
    cf_investing = Column(Float)
    cf_financing = Column(Float)
    pdf_url = Column(String)

    company = relationship("Company", back_populates="financial_reports")
