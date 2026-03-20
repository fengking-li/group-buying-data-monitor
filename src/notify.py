import os
import requests
import json
import logging

class FeishuNotifier:
    """
    Feishu (Lark) integration for sending notifications and logs.
    Uses the Custom Webhook Bot interface.
    """
    def __init__(self, webhook_url=None):
        self.webhook_url = webhook_url or os.getenv("FEISHU_WEBHOOK_URL")
        # For @ mentions, we can pass a user ID
        self.admin_id = os.getenv("FEISHU_ADMIN_ID", "all")

    def send_markdown(self, title, content):
        """
        Sends an Interactive Markdown Card.
        Based on requirements: data is sent to Feishu and automatically distributed.
        """
        if not self.webhook_url:
            logging.warning("FEISHU_WEBHOOK_URL is not configured. Skipping notification.")
            return False

        headers = {
            "Content-Type": "application/json"
        }
        
        # Build the Feishu Interactive Message payload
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
            logging.info("Notification successfully sent to Feishu.")
            return True
        except requests.exceptions.RequestException as e:
            logging.error(f"Failed to send notification to Feishu: {e}")
            return False

if __name__ == "__main__":
    # Test execution
    notifier = FeishuNotifier()
    # Uncomment and provide a valid URL to test the bot message
    # notifier.webhook_url = "https://open.feishu.cn/open-apis/bot/v2/hook/..."
    # notifier.send_markdown("📊 Report for 'Chinese Dragon' Restaurant", "**Score:** 4.8\n**New Reviews:** +12\n**Status:** All good!")
