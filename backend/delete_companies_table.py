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

# 'companies' テーブルが存在すれば削除
if 'companies' in metadata.tables:
    companies_table = Table('companies', metadata, autoload_with=engine)
    companies_table.drop(engine)
    print("'companies' table dropped successfully.")
else:
    print("'companies' table does not exist.")
