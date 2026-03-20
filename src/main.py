import os
import time
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv

from notify import FeishuNotifier
from scrapers.reviews import get_all_reviews
from scrapers.delivery import get_all_delivery_stats

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def parse_reviews_job():
    """
    Задача для парсинга отзывов (Dianping, Douyin, Amap).
    По заданию: запускается каждые 2 часа (с 10:00 до 20:00).
    """
    logger.info("Запуск задачи: Парсинг отзывов...")
    results = get_all_reviews({"dianping_id": "12345678", "douyin_url": "test", "amap_url": "test"})
    
    report_lines = []
    for r in results:
        report_lines.append(f"**Платформа:** {r.get('platform')}\n**Новых отзывов:** {r.get('new_reviews')}\n**Балл:** {r.get('avg_score')}\n---")
    
    report = "\n".join(report_lines) if report_lines else "Нет новых данных."
    notifier = FeishuNotifier()
    notifier.send_markdown("🗣 Отчет по отзывам (Обед)", report)

def parse_delivery_job():
    """
    Задача для парсинга внешних заказов (Meituan, Ele.me).
    По заданию: запускается во время пиковых часов.
    """
    logger.info("Запуск задачи: Парсинг доставки (外卖)...")
    stats = get_all_delivery_stats("test_shop_123")
    
    report_lines = []
    for s in stats:
        report_lines.append(f"**Платформа:** {s.get('platform')}\n**Заказы:** {s.get('valid_orders')}\n**Конверсия:** {s.get('conversion_rate')}\n---")
        
    report = "\n".join(report_lines) if report_lines else "Нет новых данных."
    notifier = FeishuNotifier()
    notifier.send_markdown("🛵 Отчет по доставке (Пик)", report)

def main():
    load_dotenv()
    logger.info("Инициализация Data Monitor Skill Orchestrator...")
    
    scheduler = BackgroundScheduler()
    
    # 1. Парсинг отзывов: каждые 2 часа с 10 до 20
    scheduler.add_job(parse_reviews_job, 'cron', hour='10-20/2')
    
    # 2. Парсинг доставки: каждые 30 минут во время午餐 (10:30-12:30)
    scheduler.add_job(parse_delivery_job, 'cron', hour='10-12', minute='*/30')
    
    # 3. Парсинг доставки: каждые 30 минут во время晚餐 (17:00-19:00)
    scheduler.add_job(parse_delivery_job, 'cron', hour='17-19', minute='*/30')
    
    scheduler.start()
    logger.info("Оркестратор запущен. Ожидание расписания...")
    
    try:
        # Для теста: сразу вызываем задачи разок, чтобы проверить
        parse_reviews_job()
        parse_delivery_job()
        
        while True:
            time.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        logger.info("Оркестратор остановлен.")

if __name__ == "__main__":
    main()
