#!/usr/bin/env python3
"""
飞书机器人通知器
通过飞书Webhook发送富文本消息
"""

import json
import logging
import requests
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

class MessageType(Enum):
    """消息类型"""
    DAILY_REPORT = "daily_report"  # 每日报告
    REAL_TIME_ALERT = "real_time_alert"  # 实时告警
    TASK_COMPLETION = "task_completion"  # 任务完成
    ERROR_NOTIFICATION = "error_notification"  # 错误通知

@dataclass
class ShopMetric:
    """门店指标"""
    shop_id: str
    shop_name: str
    platform: str
    metrics: Dict[str, Any]
    timestamp: datetime
    success: bool = True
    error_message: Optional[str] = None

@dataclass
class ReportData:
    """报告数据"""
    report_id: str
    report_type: MessageType
    title: str
    content: str
    metrics: List[ShopMetric]
    timestamp: datetime
    summary: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.summary is None:
            self.summary = {}

class FeishuNotifier:
    """飞书通知器"""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
        self.logger = logging.getLogger("FeishuNotifier")
        
        # 飞书卡片消息颜色
        self.COLORS = {
            MessageType.DAILY_REPORT: "blue",
            MessageType.REAL_TIME_ALERT: "red",
            MessageType.TASK_COMPLETION: "green",
            MessageType.ERROR_NOTIFICATION: "orange"
        }
    
    def send_message(self, title: str, content: str, message_type: MessageType = MessageType.DAILY_REPORT,
                     at_users: List[str] = None, at_all: bool = False) -> bool:
        """发送简单文本消息"""
        try:
            # 构建消息内容
            message = {
                "msg_type": "text",
                "content": {
                    "text": f"{title}\n\n{content}"
                }
            }
            
            # 添加@功能
            if at_users or at_all:
                text = message["content"]["text"]
                if at_all:
                    text += "\n<at user_id=\"all\">所有人</at>"
                if at_users:
                    for user in at_users:
                        text += f"\n<at user_id=\"{user}\">{user}</at>"
                message["content"]["text"] = text
            
            response = requests.post(
                self.webhook_url,
                headers={"Content-Type": "application/json"},
                json=message,
                timeout=10
            )
            
            if response.status_code == 200:
                self.logger.info(f"飞书消息发送成功: {title}")
                return True
            else:
                self.logger.error(f"飞书消息发送失败: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"发送飞书消息异常: {e}")
            return False
    
    def send_card_message(self, report_data: ReportData) -> bool:
        """发送富文本卡片消息"""
        try:
            # 根据消息类型选择颜色
            color = self.COLORS.get(report_data.report_type, "blue")
            
            # 构建卡片内容
            card = {
                "config": {
                    "wide_screen_mode": True
                },
                "header": {
                    "title": {
                        "tag": "plain_text",
                        "content": report_data.title
                    },
                    "template": color
                },
                "elements": []
            }
            
            # 添加报告内容
            if report_data.content:
                card["elements"].append({
                    "tag": "markdown",
                    "content": f"**报告摘要**\n{report_data.content}"
                })
            
            # 添加指标数据
            if report_data.metrics:
                # 成功和失败的统计
                success_count = sum(1 for m in report_data.metrics if m.success)
                fail_count = len(report_data.metrics) - success_count
                
                card["elements"].append({
                    "tag": "div",
                    "text": {
                        "tag": "plain_text",
                        "content": f"📊 数据采集统计: 成功 {success_count} 个, 失败 {fail_count} 个"
                    },
                    "fields": [
                        {
                            "is_short": True,
                            "text": {
                                "tag": "lark_md",
                                "content": f"**采集时间:**\n{report_data.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
                            }
                        },
                        {
                            "is_short": True,
                            "text": {
                                "tag": "lark_md",
                                "content": f"**报告类型:**\n{report_data.report_type.value}"
                            }
                        }
                    ]
                })
                
                # 添加成功门店的指标表格
                success_metrics = [m for m in report_data.metrics if m.success]
                if success_metrics:
                    # 构建表格内容
                    table_content = "| 门店 | 平台 | 评分 | 评论数 | 状态 |\n|---|---|---|---|---|\n"
                    
                    for metric in success_metrics[:10]:  # 最多显示10条
                        rating = metric.metrics.get('rating', 'N/A')
                        review_count = metric.metrics.get('review_count', 'N/A')
                        
                        table_content += f"| {metric.shop_name} | {metric.platform} | {rating} | {review_count} | ✅ 成功 |\n"
                    
                    if len(success_metrics) > 10:
                        table_content += f"| ... 等 {len(success_metrics) - 10} 个门店 | ... | ... | ... | ... |\n"
                    
                    card["elements"].append({
                        "tag": "markdown",
                        "content": f"**成功采集的门店**\n{table_content}"
                    })
                
                # 添加失败门店列表
                fail_metrics = [m for m in report_data.metrics if not m.success]
                if fail_metrics:
                    fail_content = "**采集失败的门店:**\n"
                    for metric in fail_metrics[:5]:  # 最多显示5条
                        fail_content += f"- {metric.shop_name} ({metric.platform}): {metric.error_message}\n"
                    
                    if len(fail_metrics) > 5:
                        fail_content += f"- ... 等 {len(fail_metrics) - 5} 个失败门店\n"
                    
                    card["elements"].append({
                        "tag": "markdown",
                        "content": fail_content
                    })
            
            # 添加摘要信息
            if report_data.summary:
                summary_content = "**数据摘要**\n"
                for key, value in report_data.summary.items():
                    summary_content += f"- {key}: {value}\n"
                
                card["elements"].append({
                    "tag": "markdown",
                    "content": summary_content
                })
            
            # 添加时间戳
            card["elements"].append({
                "tag": "note",
                "elements": [
                    {
                        "tag": "plain_text",
                        "content": f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                    }
                ]
            })
            
            # 构建完整消息
            message = {
                "msg_type": "interactive",
                "card": card
            }
            
            # 发送请求
            response = requests.post(
                self.webhook_url,
                headers={"Content-Type": "application/json"},
                json=message,
                timeout=10
            )
            
            if response.status_code == 200:
                self.logger.info(f"飞书卡片消息发送成功: {report_data.title}")
                return True
            else:
                self.logger.error(f"飞书卡片消息发送失败: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"发送飞书卡片消息异常: {e}")
            return False
    
    def send_daily_report(self, metrics: List[ShopMetric], date: datetime = None) -> bool:
        """发送每日报告"""
        if date is None:
            date = datetime.now()
        
        # 计算统计信息
        success_count = sum(1 for m in metrics if m.success)
        fail_count = len(metrics) - success_count
        
        # 平台分布
        platforms = {}
        for metric in metrics:
            platform = metric.platform
            platforms[platform] = platforms.get(platform, 0) + 1
        
        platform_summary = ", ".join([f"{k}: {v}" for k, v in platforms.items()])
        
        # 创建报告数据
        report_data = ReportData(
            report_id=f"daily_{date.strftime('%Y%m%d')}",
            report_type=MessageType.DAILY_REPORT,
            title=f"📊 团购数据监测日报 - {date.strftime('%Y-%m-%d')}",
            content=f"今日共采集 {len(metrics)} 个门店数据，其中 {success_count} 个成功，{fail_count} 个失败。",
            metrics=metrics,
            timestamp=date,
            summary={
                "总采集数": len(metrics),
                "成功数": success_count,
                "失败数": fail_count,
                "成功率": f"{success_count/len(metrics)*100:.1f}%" if metrics else "0%",
                "平台分布": platform_summary
            }
        )
        
        return self.send_card_message(report_data)
    
    def send_real_time_alert(self, alert_title: str, alert_content: str, 
                            severity: str = "medium", at_users: List[str] = None) -> bool:
        """发送实时告警"""
        # 根据严重程度选择颜色
        severity_colors = {
            "high": "red",
            "medium": "orange",
            "low": "yellow"
        }
        
        color = severity_colors.get(severity, "orange")
        
        # 构建告警卡片
        card = {
            "config": {
                "wide_screen_mode": True
            },
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"🚨 {alert_title}"
                },
                "template": color
            },
            "elements": [
                {
                    "tag": "markdown",
                    "content": alert_content
                },
                {
                    "tag": "div",
                    "text": {
                        "tag": "plain_text",
                        "content": f"告警级别: {severity.upper()}"
                    }
                },
                {
                    "tag": "note",
                    "elements": [
                        {
                            "tag": "plain_text",
                            "content": f"告警时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                        }
                    ]
                }
            ]
        }
        
        # 添加@功能
        if at_users:
            at_content = "**需要关注的人员:**\n"
            for user in at_users:
                at_content += f"<at user_id=\"{user}\">{user}</at> "
            
            card["elements"].insert(1, {
                "tag": "markdown",
                "content": at_content
            })
        
        try:
            message = {
                "msg_type": "interactive",
                "card": card
            }
            
            response = requests.post(
                self.webhook_url,
                headers={"Content-Type": "application/json"},
                json=message,
                timeout=10
            )
            
            if response.status_code == 200:
                self.logger.info(f"实时告警发送成功: {alert_title}")
                return True
            else:
                self.logger.error(f"实时告警发送失败: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            self.logger.error(f"发送实时告警异常: {e}")
            return False

# 配置管理器
class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = "config/config.json"):
        self.config_file = config_file
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """加载配置"""
        default_config = {
            "feishu": {
                "webhook_url": "",  # 飞书Webhook URL
                "enabled": False
            },
            "platforms": {
                "dianping": {
                    "enabled": True,
                    "requires_login": True
                },
                "meituan": {
                    "enabled": True,
                    "requires_login": False
                },
                "eleme": {
                    "enabled": True,
                    "requires_login": False
                }
            },
            "scheduler": {
                "review_interval_hours": 2,
                "food_interval_minutes": 30,
                "lunch_window": "10:30-12:30",
                "dinner_window": "17:00-19:00"
            },
            "shops": []  # 门店列表
        }
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                loaded_config = json.load(f)
                # 合并配置
                default_config.update(loaded_config)
                return default_config
        except FileNotFoundError:
            self.logger.warning(f"配置文件不存在: {self.config_file}, 使用默认配置")
            return default_config
        except json.JSONDecodeError as e:
            self.logger.error(f"配置文件格式错误: {e}, 使用默认配置")
            return default_config
    
    def save_config(self):
        """保存配置"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            self.logger.error(f"保存配置失败: {e}")
            return False
    
    def get_feishu_webhook(self) -> str:
        """获取飞书Webhook URL"""
        return self.config.get("feishu", {}).get("webhook_url", "")
    
    def get_enabled_platforms(self) -> List[str]:
        """获取启用的平台列表"""
        platforms = []
        for platform, settings in self.config.get("platforms", {}).items():
            if settings.get("enabled", False):
                platforms.append(platform)
        return platforms
    
    def get_shop_list(self) -> List[Dict[str, Any]]:
        """获取门店列表"""
        return self.config.get("shops", [])

if __name__ == "__main__":
    # 测试飞书通知器
    import sys
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 测试配置
    webhook_url = "https://open.feishu.cn/open-apis/bot/v2/hook/your-webhook-token"
    
    if len(sys.argv) > 1:
        webhook_url = sys.argv[1]
    
    notifier = FeishuNotifier(webhook_url)
    
    # 测试简单消息
    print("测试简单消息...")
    success = notifier.send_message(
        title="测试消息",
        content="这是一条测试消息",
        message_type=MessageType.DAILY_REPORT
    )
    
    print(f"简单消息发送: {'成功' if success else '失败'}")
    
    # 测试卡片消息（需要实际webhook URL）
    if webhook_url and not webhook_url.endswith("your-webhook-token"):
        print("测试卡片消息...")
        
        # 创建测试数据
        test_metrics = [
            ShopMetric(
                shop_id="test001",
                shop_name="测试门店1",
                platform="dianping",
                metrics={"rating": 4.5, "review_count": 123},
                timestamp=datetime.now(),
                success=True
            ),
            ShopMetric(
                shop_id="test002",
                shop_name="测试门店2",
                platform="meituan",
                metrics={"rating": 4.2, "review_count": 89},
                timestamp=datetime.now(),
                success=True
            ),
            ShopMetric(
                shop_id="test003",
                shop_name="测试门店3",
                platform="dianping",
                metrics={},
                timestamp=datetime.now(),
                success=False,
                error_message="登录失败"
            )
        ]
        
        report_data = ReportData(
            report_id="test_report",
            report_type=MessageType.DAILY_REPORT,
            title="测试报告",
            content="这是一个测试报告",
            metrics=test_metrics,
            timestamp=datetime.now(),
            summary={
                "测试字段1": "测试值1",
                "测试字段2": "测试值2"
            }
        )
        
        success = notifier.send_card_message(report_data)
        print(f"卡片消息发送: {'成功' if success else '失败'}")
    else:
        print("未提供有效的webhook URL，跳过卡片消息测试")