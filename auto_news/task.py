from celery import Celery
import os
import logging
from .fetch_news import fetch_and_store_news

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Celery configuration
celery_app = Celery('auto_news', broker='redis://localhost:6379/0', backend='redis://localhost:6379/0')

# Configure Celery beat schedule
celery_app.conf.beat_schedule = {
    'fetch-news-every-minute': {
        'task': 'auto_news.task.fetch_news_task',
        'schedule': 60.0,  # Every 60 seconds (1 minute)
    }
}

celery_app.conf.timezone = 'UTC'

@celery_app.task(bind=True, max_retries=3)
def fetch_news_task(self):
    """
    Celery task to fetch and store news data.
    Includes retry logic and proper error handling.
    """
    try:
        logger.info("Starting fetch_news_task")
        fetch_and_store_news()
        logger.info("fetch_news_task completed successfully")
        
    except Exception as exc:
        logger.error(f"fetch_news_task failed: {str(exc)}")
        
        # Retry the task if we haven't exceeded max_retries
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying task in 30 seconds (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=exc, countdown=30)
        else:
            logger.error(f"Task failed after {self.max_retries} retries")
            raise
