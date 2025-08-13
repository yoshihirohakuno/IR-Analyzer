
import sqlite3

conn = sqlite3.connect("test.db")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
print("Tables:", cursor.fetchall())

cursor.execute("SELECT * FROM financial_reports;")
print("Data in financial_reports:")
for row in cursor.fetchall():
    print(row)

conn.close()
