import os
from sqlalchemy import create_engine, MetaData, Table
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL")

if SQLALCHEMY_DATABASE_URL is None:
    raise ValueError("DATABASE_URL environment variable is not set.")

engine = create_engine(SQLALCHEMY_DATABASE_URL)

# メタデータを作成し、テーブルをリフレクト
metadata = MetaData()
metadata.reflect(bind=engine)

# 'financial_reports' テーブルが存在すれば削除
if 'financial_reports' in metadata.tables:
    financial_reports_table = Table('financial_reports', metadata, autoload_with=engine)
    financial_reports_table.drop(engine)
    print("'financial_reports' table dropped successfully.")
else:
    print("'financial_reports' table does not exist.")
