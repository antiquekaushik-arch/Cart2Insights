import os
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text

# Locate .env in the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

print("ENV Path:", BASE_DIR / ".env")
print("ENV Exists:", (BASE_DIR / ".env").exists())
print("Password Loaded:", bool(os.getenv("DB_PASSWORD")))

# Database configuration
database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

engine = create_engine(database_url)

# Reusable SQL query function
def run_query(query):
    with engine.connect() as connection:
        return pd.read_sql(text(query), connection)

# Test connection
if __name__ == "__main__":
    try:
        result = run_query(
            "SELECT COUNT(*) AS total_orders FROM public.orders;"
        )

        print("DATABASE CONNECTED SUCCESSFULLY")
        print(result.to_string(index=False))

    except Exception as e:
        print("DATABASE CONNECTION FAILED")
        print(e)