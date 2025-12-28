from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .model import Base

DATABASE_URL = "sqlite:///data.db"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)

# Tạo bảng nếu chưa có
def init_db():
    Base.metadata.create_all(bind=engine)