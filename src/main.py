from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv
import time
import logging

from notify import FeishuNotifier
from scrapers.reviews import get_all_reviews
from scrapers.delivery import get_all_delivery_stats

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def parse_reviews_job():
    """
    Job for parsing reviews (Dianping, Douyin, Amap).
    Requirement: runs every 2 hours (from 10:00 to 20:00).
    """
    logger.info("Starting job: Parsing reviews...")
    results = get_all_reviews({"dianping_id": "12345678", "douyin_url": "test", "amap_url": "test"})
    
    report_lines = []
    for r in results:
        report_lines.append(f"**Platform:** {r.get('platform')}\n**New Reviews:** {r.get('new_reviews')}\n**Score:** {r.get('avg_score')}\n---")
    
    report = "\n".join(report_lines) if report_lines else "No new data."
    notifier = FeishuNotifier()
    notifier.send_markdown("🗣 Reviews Report (Lunch Time)", report)

def parse_delivery_job():
    """
    Job for parsing delivery orders (Meituan, Ele.me).
    Requirement: runs during peak hours.
    """
    logger.info("Starting job: Parsing delivery orders...")
    stats = get_all_delivery_stats("test_shop_123")
    
    report_lines = []
    for s in stats:
        report_lines.append(f"**Platform:** {s.get('platform')}\n**Valid Orders:** {s.get('valid_orders')}\n**Conversion Rate:** {s.get('conversion_rate')}\n---")
        
    report = "\n".join(report_lines) if report_lines else "No new data."
    notifier = FeishuNotifier()
    notifier.send_markdown("🛵 Delivery Report (Peak Time)", report)

def main():
    load_dotenv()
    logger.info("Initializing Data Monitor Skill Orchestrator...")
    
    scheduler = BackgroundScheduler()
    
    # 1. Parse reviews: every 2 hours from 10:00 to 20:00
    scheduler.add_job(parse_reviews_job, 'cron', hour='10-20/2')
    
    # 2. Parse deliveries: every 30 minutes during lunch (10:30-12:30)
    scheduler.add_job(parse_delivery_job, 'cron', hour='10-12', minute='*/30')
    
    # 3. Parse deliveries: every 30 minutes during dinner (17:00-19:00)
    scheduler.add_job(parse_delivery_job, 'cron', hour='17-19', minute='*/30')
    
    scheduler.start()
    logger.info("Orchestrator started. Waiting for scheduled jobs...")
    
    try:
        # Run jobs immediately once for testing purposes
        parse_reviews_job()
        parse_delivery_job()
        
        while True:
            time.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        logger.info("Orchestrator stopped.")

if __name__ == "__main__":
    main()
