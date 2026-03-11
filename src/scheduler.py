#!/usr/bin/env python3
"""
任务调度器
基于时间规则调度数据采集任务
集成OpenClaw Cron功能
"""

import asyncio
import logging
from typing import Dict, List, Callable, Any, Optional
from datetime import datetime, time
from dataclasses import dataclass
from enum import Enum

class TaskType(Enum):
    """任务类型"""
    REVIEW_PLATFORM = "review_platform"  # 评价平台
    FOOD_DELIVERY = "food_delivery"      # 外卖平台

class TimeWindow:
    """时间窗口"""
    
    def __init__(self, start_time: time, end_time: time, interval_minutes: int):
        self.start_time = start_time
        self.end_time = end_time
        self.interval_minutes = interval_minutes
    
    def is_within_window(self, current_time: datetime) -> bool:
        """检查当前时间是否在时间窗口内"""
        current_time_only = current_time.time()
        return self.start_time <= current_time_only <= self.end_time
    
    def get_next_run_time(self, current_time: datetime) -> datetime:
        """计算下次运行时间"""
        # 如果不在时间窗口内，则返回窗口开始时间
        if not self.is_within_window(current_time):
            # 如果当前时间早于窗口开始时间，则返回当天窗口开始时间
            if current_time.time() < self.start_time:
                next_run = datetime.combine(current_time.date(), self.start_time)
            # 如果当前时间晚于窗口结束时间，则返回下一天窗口开始时间
            else:
                next_run = datetime.combine(current_time.date(), self.start_time)
                next_run = next_run.replace(day=next_run.day + 1)
            return next_run
        
        # 在时间窗口内，计算下一个间隔时间
        minutes_since_start = (
            (current_time.hour - self.start_time.hour) * 60 +
            (current_time.minute - self.start_time.minute)
        )
        
        intervals_passed = minutes_since_start // self.interval_minutes
        next_interval = intervals_passed + 1
        
        next_minutes = self.start_time.hour * 60 + self.start_time.minute + next_interval * self.interval_minutes
        
        next_hour = next_minutes // 60
        next_minute = next_minutes % 60
        
        # 如果超出窗口结束时间，则返回下一天窗口开始时间
        next_time = time(hour=next_hour, minute=next_minute)
        if next_time > self.end_time:
            next_run = datetime.combine(current_time.date(), self.start_time)
            next_run = next_run.replace(day=next_run.day + 1)
        else:
            next_run = datetime.combine(current_time.date(), next_time)
        
        return next_run

@dataclass
class ScheduledTask:
    """调度任务"""
    task_id: str
    task_type: TaskType
    platform: str
    shop_ids: List[str]
    time_window: TimeWindow
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    
    def update_schedule(self, current_time: datetime):
        """更新任务调度时间"""
        self.next_run = self.time_window.get_next_run_time(current_time)

class TaskScheduler:
    """任务调度器"""
    
    def __init__(self):
        self.logger = logging.getLogger("TaskScheduler")
        self.tasks: Dict[str, ScheduledTask] = {}
        self.running = False
        
        # 定义评价平台时间窗口 (10:00-20:00，每2小时)
        review_window = TimeWindow(
            start_time=time(hour=10, minute=0),
            end_time=time(hour=20, minute=0),
            interval_minutes=120
        )
        
        # 定义外卖平台时间窗口
        # 午餐窗口 (10:30-12:30，每30分钟)
        lunch_window = TimeWindow(
            start_time=time(hour=10, minute=30),
            end_time=time(hour=12, minute=30),
            interval_minutes=30
        )
        
        # 晚餐窗口 (17:00-19:00，每30分钟)
        dinner_window = TimeWindow(
            start_time=time(hour=17, minute=0),
            end_time=time(hour=19, minute=0),
            interval_minutes=30
        )
        
        # 创建默认任务
        self.create_task(
            task_id="review_morning",
            task_type=TaskType.REVIEW_PLATFORM,
            platform="dianping",
            shop_ids=[],
            time_window=review_window
        )
        
        self.create_task(
            task_id="food_lunch",
            task_type=TaskType.FOOD_DELIVERY,
            platform="meituan",
            shop_ids=[],
            time_window=lunch_window
        )
        
        self.create_task(
            task_id="food_dinner",
            task_type=TaskType.FOOD_DELIVERY,
            platform="meituan",
            shop_ids=[],
            time_window=dinner_window
        )
    
    def create_task(self, task_id: str, task_type: TaskType, platform: str, 
                    shop_ids: List[str], time_window: TimeWindow) -> ScheduledTask:
        """创建新任务"""
        task = ScheduledTask(
            task_id=task_id,
            task_type=task_type,
            platform=platform,
            shop_ids=shop_ids,
            time_window=time_window
        )
        
        current_time = datetime.now()
        task.update_schedule(current_time)
        
        self.tasks[task_id] = task
        self.logger.info(f"创建任务: {task_id} ({task_type.value}), 下次运行: {task.next_run}")
        
        return task
    
    def get_due_tasks(self, current_time: datetime) -> List[ScheduledTask]:
        """获取到期的任务"""
        due_tasks = []
        
        for task in self.tasks.values():
            if task.next_run and task.next_run <= current_time:
                due_tasks.append(task)
        
        return due_tasks
    
    def mark_task_completed(self, task_id: str, success: bool = True):
        """标记任务完成"""
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task.last_run = datetime.now()
            task.update_schedule(datetime.now())
            
            status = "成功" if success else "失败"
            self.logger.info(f"任务完成: {task_id} ({status}), 下次运行: {task.next_run}")
    
    def add_shops_to_task(self, task_id: str, shop_ids: List[str]):
        """添加门店到任务"""
        if task_id in self.tasks:
            task = self.tasks[task_id]
            existing_shops = set(task.shop_ids)
            new_shops = set(shop_ids)
            task.shop_ids = list(existing_shops.union(new_shops))
            self.logger.info(f"任务 {task_id} 添加了 {len(new_shops)} 个门店")
    
    async def run_scheduler_loop(self, task_callback: Callable[[ScheduledTask], Any]):
        """运行调度器主循环"""
        self.running = True
        self.logger.info("调度器开始运行")
        
        try:
            while self.running:
                current_time = datetime.now()
                
                # 检查到期的任务
                due_tasks = self.get_due_tasks(current_time)
                
                for task in due_tasks:
                    self.logger.info(f"执行到期任务: {task.task_id}")
                    
                    try:
                        # 执行任务回调
                        await task_callback(task)
                        
                        # 标记任务完成
                        self.mark_task_completed(task.task_id, success=True)
                    except Exception as e:
                        self.logger.error(f"任务执行失败 {task.task_id}: {e}")
                        self.mark_task_completed(task.task_id, success=False)
                
                # 等待一段时间再检查
                await asyncio.sleep(60)  # 每分钟检查一次
                
        except asyncio.CancelledError:
            self.logger.info("调度器被取消")
        except Exception as e:
            self.logger.error(f"调度器错误: {e}")
        finally:
            self.running = False
            self.logger.info("调度器停止")
    
    def stop(self):
        """停止调度器"""
        self.running = False
        self.logger.info("调度器停止请求")

# OpenClaw集成部分
class OpenClawScheduler:
    """OpenClaw集成调度器"""
    
    def __init__(self):
        self.scheduler = TaskScheduler()
        self.logger = logging.getLogger("OpenClawScheduler")
    
    def generate_cron_schedule(self, task: ScheduledTask) -> str:
        """生成OpenClaw Cron表达式"""
        # 这里将任务时间转换为OpenClaw Cron表达式
        # 实际项目中需要根据任务类型和时间窗口生成合适的表达式
        
        if task.task_type == TaskType.REVIEW_PLATFORM:
            # 评价平台: 10:00-20:00每2小时
            # 使用多个cron表达式或使用OpenClaw的every功能
            return "0 10,12,14,16,18,20 * * *"
        elif task.task_type == TaskType.FOOD_DELIVERY:
            # 外卖平台: 根据时间窗口
            if task.time_window.start_time.hour == 10:  # 午餐窗口
                return "30 10-12 * * *"  # 10:30-12:30每30分钟
            else:  # 晚餐窗口
                return "0,30 17-19 * * *"  # 17:00-19:00每30分钟
        else:
            return "0 * * * *"  # 默认每小时
    
    async def create_openclaw_cron_jobs(self):
        """创建OpenClaw Cron任务"""
        # 这里需要调用OpenClaw的cron工具API
        # 实际项目中需要实现与OpenClaw的集成
        
        self.logger.info("创建OpenClaw Cron任务")
        
        for task_id, task in self.scheduler.tasks.items():
            cron_expr = self.generate_cron_schedule(task)
            self.logger.info(f"任务 {task_id}: Cron表达式 {cron_expr}")
            
            # 实际项目中需要调用OpenClaw API创建cron任务
            # await self.create_cron_job(task_id, cron_expr, task)

if __name__ == "__main__":
    # 测试调度器
    import sys
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    async def test_task_callback(task: ScheduledTask):
        print(f"执行任务回调: {task.task_id}")
        print(f"  平台: {task.platform}")
        print(f"  门店数量: {len(task.shop_ids)}")
        print(f"  任务类型: {task.task_type.value}")
    
    async def test_scheduler():
        scheduler = TaskScheduler()
        
        # 添加测试门店
        scheduler.add_shops_to_task("review_morning", ["shop001", "shop002"])
        scheduler.add_shops_to_task("food_lunch", ["shop003", "shop004"])
        
        print("调度器测试开始")
        print("按Ctrl+C停止")
        
        try:
            # 运行5分钟进行测试
            await asyncio.wait_for(
                scheduler.run_scheduler_loop(test_task_callback),
                timeout=300
            )
        except asyncio.TimeoutError:
            print("测试完成")
        except KeyboardInterrupt:
            print("用户中断")
    
    asyncio.run(test_scheduler())