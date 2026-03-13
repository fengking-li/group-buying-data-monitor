import requests
import json

class FeishuNotification:
    def __init__(self, webhook_url):
        self.webhook_url = webhook_url

    def send_notification(self, message):
        payload = {'msg_type': 'text', 'content': {'text': message}}
        headers = {'Content-Type': 'application/json'}
        try:
            response = requests.post(self.webhook_url, data=json.dumps(payload), headers=headers)
            if response.status_code == 200:
                print('Notification sent successfully')
            else:
                print(f'Failed to send notification: {response.status_code}')
        except requests.RequestException as e:
            print(f'Error sending notification: {e}')

if __name__ == '__main__':
    webhook_url = 'https://open.feishu.cn/open-apis/bot/v2/hook/your-webhook-url'  # Replace with actual Feishu webhook URL
    notification = FeishuNotification(webhook_url)
    notification.send_notification('Data fetch completed successfully!')
