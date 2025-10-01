import requests
from sqlalchemy.orm import Session
from .models import News
from .database import SessionLocal
from datetime import datetime
import os
from dotenv import load_dotenv
from .schemas import NewsArticle
import logging
from pydantic import ValidationError

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_KEY = os.getenv("NEWS_API_KEY")
URL = "https://newsapi.org/v2/everything"

def fetch_and_store_news():
   
    if not API_KEY:
        logger.error("NEWS_API_KEY environment variable not set")
        raise ValueError("NEWS_API_KEY environment variable is required")
    
    db: Session = SessionLocal()

    try:
        logger.info("Starting news fetch process")
        
        params = {
            "q": "bitcoin",
            "language": "en",
            "pageSize": 20, 
            "apiKey": API_KEY
        }
        
        logger.info(f"Making request to News API: {URL}")
        response = requests.get(URL, params=params, timeout=30)
        logger.info(f"News API Response Status: {response.status_code}")

        if response.status_code != 200:
            logger.error(f"Failed to fetch news. Status: {response.status_code}, Response: {response.text}")
            raise Exception(f"News API request failed with status {response.status_code}")

        data = response.json()
        articles = data.get("articles", [])
        logger.info(f"Total Articles Fetched: {len(articles)}")

        if not articles:
            logger.warning("No articles found in API response")
            return

        successful_saves = 0
        skipped_articles = 0
        failed_validations = 0

        for raw_article in articles:
            try:
                # Validate article data
                article = NewsArticle(**raw_article) 
                logger.debug(f"Processing article: {article.title}")

                # Check if already exists
                existing_article = db.query(News).filter(News.title == article.title).first()
                if existing_article:
                    logger.debug(f"Article already exists, skipping: {article.title}")
                    skipped_articles += 1
                    continue

                # Create new news item
                news_item = News(
                    author=article.author,
                    title=article.title,
                    description=article.description,
                    url=str(article.url),
                    published_at=article.publishedAt,
                    content=article.content
                )

                db.add(news_item)
                successful_saves += 1
                logger.debug(f"Added article to database: {article.title}")

            except ValidationError as e:
                failed_validations += 1
                logger.warning(f"Validation failed for article: {raw_article.get('title', 'Unknown')}, Error: {e}")
                continue
            except Exception as e:
                logger.error(f"Error processing article {raw_article.get('title', 'Unknown')}: {str(e)}")
                continue

        # Commit all changes
        db.commit()
        logger.info(f"News fetch completed successfully. Saved: {successful_saves}, Skipped: {skipped_articles}, Failed validation: {failed_validations}")

    except requests.exceptions.RequestException as e:
        logger.error(f"Network error while fetching news: {str(e)}")
        db.rollback()
        raise
    except Exception as e:
        logger.error(f"Unexpected error occurred while fetching or storing news: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()
        logger.debug("Database connection closed")

