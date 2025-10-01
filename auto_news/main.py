from fastapi import FastAPI, HTTPException, Depends, Query, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, date
from typing import Optional, List
import time
import logging
from auto_news.database import Base, engine, SessionLocal
from auto_news.models import News

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Auto News API", version="1.0.0")

# Custom Timing Middleware
class TimingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        logger.info(f"Processing request: {request.method} {request.url}")
        
        try:
            response = await call_next(request)
            process_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            # Add timing to response headers
            response.headers["X-Process-Time"] = str(process_time)
            
            logger.info(f"Request completed in {process_time:.2f}ms")
            return response
            
        except Exception as e:
            process_time = (time.time() - start_time) * 1000
            logger.error(f"Request failed after {process_time:.2f}ms: {str(e)}")
            raise

# Add middleware to app
app.add_middleware(TimingMiddleware)

# Create database tables with error handling
try:
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")
except Exception as e:
    logger.error(f"Failed to create database tables: {str(e)}")
    logger.warning("Application will start but database operations may fail")

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    start_time = time.time()
    logger.info("Home endpoint accessed")
    result = {"message": "Welcome to the Auto News API"}
    process_time = (time.time() - start_time) * 1000
    result["total_time_taken"] = round(process_time, 2)
    return result

@app.get("/news")
def get_news(
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    db: Session = Depends(get_db)
):
    """
    Get news articles from the database.
    
    - **date**: Filter news by date in YYYY-MM-DD format (optional)
    """
    start_time = time.time()
    try:
        logger.info(f"Fetching news with date filter: {date}")
        
        query = db.query(News)
        
        if date:
            try:
                # Parse the date string
                filter_date = datetime.strptime(date, "%Y-%m-%d").date()
                
                # Filter by date (comparing only the date part of published_at)
                query = query.filter(
                    db.func.date(News.published_at) == filter_date
                )
                logger.info(f"Applied date filter: {filter_date}")
                
            except ValueError:
                logger.error(f"Invalid date format provided: {date}")
                raise HTTPException(
                    status_code=400,
                    detail="Invalid date format. Please use YYYY-MM-DD format."
                )
        
        # Execute query and get results
        news_articles = query.order_by(News.published_at.desc()).all()
        
        # Convert to dictionary format
        result = []
        for article in news_articles:
            result.append({
                "id": article.id,
                "author": article.author,
                "title": article.title,
                "description": article.description,
                "url": str(article.url),
                "published_at": article.published_at.isoformat() if article.published_at else None,
                "content": article.content,
                "created_at": article.created_at.isoformat() if article.created_at else None
            })
        
        logger.info(f"Successfully retrieved {len(result)} news articles")
        
        # Add timing information
        process_time = (time.time() - start_time) * 1000
        return {
            "data": result,
            "total_time_taken": round(process_time, 2)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching news: {str(e)}")
        process_time = (time.time() - start_time) * 1000
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal server error while fetching news",
                "total_time_taken": round(process_time, 2)
            }
        )
