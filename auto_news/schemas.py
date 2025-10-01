# schemas.py
from pydantic import BaseModel, HttpUrl
from typing import Optional
from datetime import datetime

class NewsArticle(BaseModel):
    author: Optional[str]
    title: str
    description: Optional[str]
    url: HttpUrl
    publishedAt: Optional[datetime]
    content: Optional[str]
