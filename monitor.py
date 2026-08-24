import json
import requests
from datetime import datetime

def load_config():
    with open('config.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def send_feishu_notification(webhook_url, title, content_list):
    headers = {"Content-Type": "application/json"}
    elements = [{"tag": "div", "text": {"tag": "lark_md", "content": text}} for text in content_list]
    payload = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {"tag": "plain_text", "content": f"📊 {title}"},
                "template": "blue"
            },
            "elements": elements
        }
    }
    response = requests.post(webhook_url, json=payload, headers=headers)
    return response.status_code == 200

def scrape_review_platforms():
    return [
        "**大众点评**: 评分 4.8 | 评价数 1,240 | 榜单 No.2",
        "**抖音来客**: 消费人数 3,520 | 满意度 98%",
        "**高德地图**: 回头率 42% | 区域排名 No.1"
    ]

def scrape_delivery_platforms():
    return [
        "**美团外卖**: 实时订单量 142 | 转化率 18.5% | 门店评分 4.9",
        "**饿了么**: 实时订单量 89 | 转化率 14.2% | 门店评分 4.8",
        "**京东到家**: 实时订单量 34 | 转化率 11.0% | 门店评分 4.7"
    ]

def run_job(job_type):
    config = load_config()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    if job_type == "reviews":
        data = scrape_review_platforms()
        title = f"评价平台监控简报 ({now})"
    else:
        data = scrape_delivery_platforms()
        title = f"外卖平台实时简报 ({now})"

    send_feishu_notification(config["feishu_webhook"], title, data)

if __name__ == "__main__":
    import sys
    job = sys.argv[1] if len(sys.argv) > 1 else "reviews"
    run_job(job)