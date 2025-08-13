from database import Base, engine
import models

print("Attempting to create database tables...")
models.Base.metadata.create_all(bind=engine)
print("Database tables creation attempt complete.")
