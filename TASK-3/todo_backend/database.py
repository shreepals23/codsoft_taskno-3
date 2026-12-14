import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# MySQL: mysql+pymysql://user:password@localhost/todo_db
URL = os.getenv("DATABASE_URL", "sqlite:///./todo.db")
engine = create_engine(URL, connect_args={"check_same_thread": False} if URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
