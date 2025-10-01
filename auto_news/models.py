from sqlalchemy import Column, Integer, String, Text, DateTime
from .database import Base
from datetime import datetime

class News(Base):
    __tablename__ = "news"
    id = Column(Integer, primary_key=True, index=True)
    author = Column(String(255), nullable=True)
    title = Column(String(512))
    description = Column(Text, nullable=True)
    url = Column(String(512), unique=True)
    url_to_image = Column(String(512), nullable=True)
    published_at = Column(DateTime)
    content = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
