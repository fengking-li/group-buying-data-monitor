import os
import requests
import json
import logging

class FeishuNotifier:
    """
    Интеграция с Feishu (Lark) для отправки уведомлений и логов.
    Использует Custom Webhook Bot интерфейс.
    """
    def __init__(self, webhook_url=None):
        self.webhook_url = webhook_url or os.getenv("FEISHU_WEBHOOK_URL")
        # Для @ упоминаний можно передавать ID пользователя
        self.admin_id = os.getenv("FEISHU_ADMIN_ID", "all") 

    def send_markdown(self, title, content):
        """
        Отправка Markdown карточки (Interactive Card).
        По заданию: данные отсылаются в Feishu и автоматически распределяются.
        """
        if not self.webhook_url:
            logging.warning("FEISHU_WEBHOOK_URL не настроен. Пропуск отправки.")
            return False

        headers = {
            "Content-Type": "application/json"
        }
        
        # Формируем структуру сообщения Feishu Interactive Message
        payload = {
            "msg_type": "interactive",
            "card": {
                "config": {
                    "wide_screen_mode": True
                },
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": title
                    },
                    "template": "blue"
                },
                "elements": [
                    {
                        "tag": "markdown",
                        "content": content + f"\n\n<at id={self.admin_id}></at>"
                    }
                ]
            }
        }

        try:
            response = requests.post(self.webhook_url, headers=headers, json=payload)
            response.raise_for_status()
            logging.info("Уведомление успешно отправлено в Feishu.")
            return True
        except requests.exceptions.RequestException as e:
            logging.error(f"Ошибка отправки в Feishu: {e}")
            return False

if __name__ == "__main__":
    # Тест
    notifier = FeishuNotifier()
    # Раскомментируйте с валидным URL для проверки работы бота
    # notifier.webhook_url = "https://open.feishu.cn/open-apis/bot/v2/hook/..."
    # notifier.send_markdown("📊 Отчет по ресторану 'Китайский Дракон'", "**Оценка:** 4.8\n**Новых отзывов:** +12\n**Статус:** Всё отлично!")
