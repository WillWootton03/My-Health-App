# SQL Models
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.dialects.postgresql import UUID as psqlUUID
from sqlalchemy.ext.declarative import declarative_base

from pathlib import Path
import os
from dotenv import load_dotenv

# Gets the absolute path for dotenv
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Connect to AWS RDS Database
db_pass = os.environ.get('DB_PASSWORD')
db_user = os.environ.get("DB_USER")
db_host = os.environ.get("DB_HOST")
db_port = os.environ.get("DB_PORT")
db_name = os.environ.get("DB_NAME")
db_url = f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}?sslmode=require"

engine = create_engine(db_url)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
