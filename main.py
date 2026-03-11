#!/usr/bin/env python3
"""
团购+外卖数据监测系统 - 主程序
集成数据采集、调度和飞书通知
"""

import asyncio
import logging
import signal
import sys
import os
from datetime import datetime
from typing import List, Dict, Any

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data_collector import CollectorFactory, ShopInfo, CollectedData
from scheduler import TaskScheduler, ScheduledTask, TaskType
from feishu_notifier import FeishuNotifier, MessageType, ShopMetric, ReportData
from config_manager import ConfigManager

class GroupBuyingMonitor:
    """团购监测系统主类"""
    
    def __init__(self, config_path: str = "config/config.json"):
        self.config_path = config_path
        self.config = ConfigManager(config_path)
        self.logger = self.setup_logging()
        
        # 初始化组件
        self.collector_factory = CollectorFactory()
        self.scheduler = TaskScheduler()
        self.notifier = None
        
        # 飞书通知器
        feishu_webhook = self.config.get_feishu_webhook()
        if feishu_webhook:
            self.notifier = FeishuNotifier(feishu_webhook)
        
        # 运行时状态
        self.running = False
        self.collected_data: List[CollectedData] = []
        self.shop_info_cache: Dict[str, ShopInfo] = {}
        
        # 加载门店信息
        self.load_shops()
        
        self.logger.info("团购监测系统初始化完成")
    
    def setup_logging(self) -> logging.Logger:
        """设置日志"""
        log_config = self.config.config.get("logging", {})
        log_level = getattr(logging, log_config.get("level", "INFO"))
        log_file = log_config.get("file", "logs/monitoring.log")
        
        # 创建日志目录
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 配置日志
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        return logging.getLogger("GroupBuyingMonitor")
    
    def load_shops(self):
        """加载门店信息"""
        shops = self.config.get_shop_list()
        
        for shop_config in shops:
            shop_id = shop_config["shop_id"]
            shop_name = shop_config["name"]
            
            # 为每个平台创建门店信息
            for platform, platform_config in shop_config.get("platforms", {}).items():
                platform_shop_id = f"{shop_id}_{platform}"
                
                shop_info = ShopInfo(
                    shop_id=platform_shop_id,
                    name=shop_name,
                    platform=platform,
                    url=platform_config.get("url", ""),
                    credentials=platform_config.get("credentials")
                )
                
                self.shop_info_cache[platform_shop_id] = shop_info
                
                # 添加到调度任务
                if platform in ["dianping", "douyin", "gaode"]:
                    # 评价平台
                    self.scheduler.add_shops_to_task("review_morning", [platform_shop_id])
                elif platform in ["meituan", "eleme"]:
                    # 外卖平台
                    self.scheduler.add_shops_to_task("food_lunch", [platform_shop_id])
                    self.scheduler.add_shops_to_task("food_dinner", [platform_shop_id])
        
        self.logger.info(f"已加载 {len(shops)} 个门店，共 {len(self.shop_info_cache)} 个平台任务")
    
    async def execute_collection_task(self, task: ScheduledTask):
        """执行数据采集任务"""
        self.logger.info(f"开始执行采集任务: {task.task_id}")
        
        collected_results = []
        
        for shop_id in task.shop_ids:
            if shop_id not in self.shop_info_cache:
                self.logger.warning(f"门店ID不存在: {shop_id}")
                continue
            
            shop_info = self.shop_info_cache[shop_id]
            
            # 创建采集器
            collector = self.collector_factory.create_collector(shop_info.platform)
            if not collector:
                self.logger.error(f"不支持的平台: {shop_info.platform}")
                continue
            
            # 执行采集
            try:
                result = await collector.collect(shop_info)
                self.collected_data.append(result)
                collected_results.append(result)
                
                if result.success:
                    self.logger.info(f"采集成功: {shop_info.name} ({shop_info.platform})")
                else:
                    self.logger.error(f"采集失败: {shop_info.name} ({shop_info.platform}): {result.error_message}")
                    
            except Exception as e:
                self.logger.error(f"采集异常: {shop_info.name} ({shop_info.platform}): {e}")
        
        # 发送通知
        if collected_results and self.notifier:
            await self.send_collection_report(task, collected_results)
        
        self.logger.info(f"采集任务完成: {task.task_id}, 共处理 {len(collected_results)} 个门店")
    
    async def send_collection_report(self, task: ScheduledTask, results: List[CollectedData]):
        """发送采集报告"""
        # 转换为飞书指标格式
        metrics = []
        for result in results:
            shop_info = self.shop_info_cache.get(result.shop_id)
            if not shop_info:
                continue
            
            metric = ShopMetric(
                shop_id=result.shop_id,
                shop_name=shop_info.name,
                platform=result.platform,
                metrics=result.metrics,
                timestamp=result.timestamp,
                success=result.success,
                error_message=result.error_message
            )
            metrics.append(metric)
        
        # 确定报告类型
        if task.task_type == TaskType.REVIEW_PLATFORM:
            report_type = MessageType.DAILY_REPORT
            title = f"📊 评价平台数据采集报告 - {datetime.now().strftime('%H:%M')}"
        else:
            report_type = MessageType.TASK_COMPLETION
            title = f"🚀 外卖平台数据采集报告 - {datetime.now().strftime('%H:%M')}"
        
        # 创建报告数据
        report_data = ReportData(
            report_id=f"{task.task_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            report_type=report_type,
            title=title,
            content=f"任务 {task.task_id} 已完成，共采集 {len(results)} 个门店数据。",
            metrics=metrics,
            timestamp=datetime.now()
        )
        
        # 发送报告
        success = self.notifier.send_card_message(report_data)
        
        if success:
            self.logger.info(f"报告发送成功: {title}")
        else:
            self.logger.error(f"报告发送失败: {title}")
    
    async def run_health_check(self):
        """运行健康检查"""
        while self.running:
            try:
                await asyncio.sleep(300)  # 每5分钟检查一次
                
                # 检查最近采集成功率
                recent_data = [d for d in self.collected_data 
                              if (datetime.now() - d.timestamp).total_seconds() < 3600]  # 最近1小时
                
                if recent_data:
                    success_rate = sum(1 for d in recent_data if d.success) / len(recent_data)
                    
                    if success_rate < 0.8:  # 成功率低于80%
                        alert_msg = f"数据采集成功率低: {success_rate:.1%} (最近1小时)"
                        self.logger.warning(alert_msg)
                        
                        if self.notifier:
                            self.notifier.send_real_time_alert(
                                alert_title="数据采集异常",
                                alert_content=alert_msg,
                                severity="medium"
                            )
                
                self.logger.debug("健康检查完成")
                
            except Exception as e:
                self.logger.error(f"健康检查异常: {e}")
    
    async def run_daily_report(self):
        """运行每日报告"""
        while self.running:
            try:
                now = datetime.now()
                
                # 计算到第二天08:00的等待时间
                target_time = now.replace(hour=8, minute=0, second=0, microsecond=0)
                if now >= target_time:
                    target_time = target_time.replace(day=target_time.day + 1)
                
                wait_seconds = (target_time - now).total_seconds()
                self.logger.info(f"距离下次每日报告还有 {wait_seconds/3600:.1f} 小时")
                
                await asyncio.sleep(wait_seconds)
                
                # 发送每日报告
                if self.notifier:
                    # 获取最近24小时的数据
                    one_day_ago = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                    daily_data = [d for d in self.collected_data if d.timestamp >= one_day_ago]
                    
                    if daily_data:
                        # 转换为飞书指标格式
                        metrics = []
                        for result in daily_data:
                            shop_info = self.shop_info_cache.get(result.shop_id)
                            if not shop_info:
                                continue
                            
                            metric = ShopMetric(
                                shop_id=result.shop_id,
                                shop_name=shop_info.name,
                                platform=result.platform,
                                metrics=result.metrics,
                                timestamp=result.timestamp,
                                success=result.success,
                                error_message=result.error_message
                            )
                            metrics.append(metric)
                        
                        # 发送每日报告
                        success = self.notifier.send_daily_report(metrics, datetime.now())
                        
                        if success:
                            self.logger.info("每日报告发送成功")
                        else:
                            self.logger.error("每日报告发送失败")
                
            except Exception as e:
                self.logger.error(f"每日报告异常: {e}")
                await asyncio.sleep(3600)  # 出错后等待1小时
    
    async def run_main_loop(self):
        """运行主循环"""
        self.running = True
        self.logger.info("团购监测系统开始运行")
        
        # 启动健康检查
        health_task = asyncio.create_task(self.run_health_check())
        
        # 启动每日报告
        daily_report_task = asyncio.create_task(self.run_daily_report())
        
        # 启动调度器
        try:
            await self.scheduler.run_scheduler_loop(self.execute_collection_task)
        except asyncio.CancelledError:
            self.logger.info("调度器被取消")
        except Exception as e:
            self.logger.error(f"调度器异常: {e}")
        finally:
            self.running = False
            
            # 取消其他任务
            health_task.cancel()
            daily_report_task.cancel()
            
            try:
                await health_task
                await daily_report_task
            except asyncio.CancelledError:
                pass
            
            self.logger.info("团购监测系统停止运行")
    
    def shutdown(self):
        """关闭系统"""
        self.logger.info("收到关闭信号，正在停止系统...")
        self.running = False
        self.scheduler.stop()

async def main():
    """主函数"""
    # 解析命令行参数
    import argparse
    
    parser = argparse.ArgumentParser(description='团购+外卖数据监测系统')
    parser.add_argument('--config', '-c', default='config/config.json',
                       help='配置文件路径 (默认: config/config.json)')
    parser.add_argument('--test', '-t', action='store_true',
                       help='测试模式，仅运行一次采集')
    
    args = parser.parse_args()
    
    # 创建监测系统实例
    monitor = GroupBuyingMonitor(args.config)
    
    # 设置信号处理
    def signal_handler(signum, frame):
        monitor.shutdown()
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    if args.test:
        # 测试模式
        print("运行测试模式...")
        
        # 运行一次采集任务
        test_task = ScheduledTask(
            task_id="test_task",
            task_type=TaskType.REVIEW_PLATFORM,
            platform="dianping",
            shop_ids=list(monitor.shop_info_cache.keys())[:1],  # 测试第一个门店
            time_window=None,
            last_run=None,
            next_run=None
        )
        
        await monitor.execute_collection_task(test_task)
        print("测试完成")
    else:
        # 正常模式
        await monitor.run_main_loop()

if __name__ == "__main__":
    # 运行主程序
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("程序被用户中断")
    except Exception as e:
        print(f"程序异常: {e}")
        sys.exit(1)