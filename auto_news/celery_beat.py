from celery.schedules import crontab
from .task import celery_app
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Celery beat schedule configuration
celery_app.conf.beat_schedule = {
    "fetch-news-every-minute": {
        "task": "auto_news.task.fetch_news_task",
        "schedule": crontab(minute="*"),  # Run every minute
    }
}

celery_app.conf.timezone = 'UTC'

logger.info("Celery beat schedule configured to run news fetch every minute")
