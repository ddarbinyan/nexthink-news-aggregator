from sqlalchemy import create_engine, Column, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./news.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
class Article(Base):
    __tablename__ = "articles"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    url = Column(String, unique=True, index=True, nullable=False)
    source = Column(String, nullable=False)
    published_at = Column(DateTime(timezone=True), nullable=False)
    author = Column(String, nullable=True)
    category = Column(String)
    summary = Column(Text, nullable=True)
    keywords = Column(String, nullable=True)
