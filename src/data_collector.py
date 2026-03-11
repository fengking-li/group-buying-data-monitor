#!/usr/bin/env python3
"""
数据采集器核心模块
支持多平台数据采集，包含反爬虫策略和错误处理
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime
import random
import time

# 尝试导入Playwright，如果不可用则使用备用方案
try:
    from playwright.async_api import async_playwright, Page, Browser
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("警告: Playwright不可用，将使用备用HTTP客户端")

@dataclass
class PlatformConfig:
    """平台配置"""
    name: str  # 平台名称
    url: str  # 基础URL
    requires_login: bool = False  # 是否需要登录
    login_url: Optional[str] = None  # 登录URL
    data_selectors: Dict[str, str] = None  # 数据选择器
    request_interval: int = 5  # 请求间隔(秒)
    max_retries: int = 3  # 最大重试次数
    
    def __post_init__(self):
        if self.data_selectors is None:
            self.data_selectors = {}

@dataclass
class ShopInfo:
    """门店信息"""
    shop_id: str
    name: str
    platform: str
    url: str
    credentials: Optional[Dict[str, str]] = None  # 登录凭据

@dataclass
class CollectedData:
    """采集的数据"""
    shop_id: str
    platform: str
    timestamp: datetime
    metrics: Dict[str, Any]  # 指标数据
    raw_data: Optional[str] = None  # 原始数据
    success: bool = True
    error_message: Optional[str] = None

class DataCollector:
    """数据采集器基类"""
    
    def __init__(self, config: PlatformConfig):
        self.config = config
        self.logger = logging.getLogger(f"DataCollector.{config.name}")
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15"
        ]
    
    async def collect(self, shop: ShopInfo) -> CollectedData:
        """采集数据（子类必须实现）"""
        raise NotImplementedError
    
    async def login_if_needed(self, page: Page, shop: ShopInfo) -> bool:
        """如果需要，执行登录"""
        if not self.config.requires_login or not shop.credentials:
            return True
        
        try:
            self.logger.info(f"正在登录 {shop.platform} 门店 {shop.name}")
            await page.goto(self.config.login_url or self.config.url)
            await page.wait_for_timeout(2000)
            
            # 这里需要根据具体平台实现登录逻辑
            # 示例：填写用户名密码
            if 'username' in shop.credentials and 'password' in shop.credentials:
                await page.fill('input[name="username"]', shop.credentials['username'])
                await page.fill('input[name="password"]', shop.credentials['password'])
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(3000)
            
            # 检查是否登录成功
            # 实际项目中需要根据平台特点检查登录状态
            return True
        except Exception as e:
            self.logger.error(f"登录失败: {e}")
            return False
    
    def get_random_user_agent(self) -> str:
        """获取随机User-Agent"""
        return random.choice(self.user_agents)
    
    async def safe_wait(self, min_ms: int = 1000, max_ms: int = 3000):
        """安全等待，模拟人类行为"""
        wait_time = random.randint(min_ms, max_ms) / 1000.0
        await asyncio.sleep(wait_time)

class DianPingCollector(DataCollector):
    """大众点评采集器"""
    
    def __init__(self):
        config = PlatformConfig(
            name="dianping",
            url="https://www.dianping.com",
            requires_login=True,
            login_url="https://account.dianping.com/login",
            request_interval=10,  # 大众点评反爬严格，间隔更长
            max_retries=5
        )
        super().__init__(config)
    
    async def collect(self, shop: ShopInfo) -> CollectedData:
        """采集大众点评数据"""
        start_time = datetime.now()
        
        try:
            if not PLAYWRIGHT_AVAILABLE:
                raise RuntimeError("Playwright不可用，无法采集大众点评数据")
            
            async with async_playwright() as p:
                # 启动浏览器
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=self.get_random_user_agent(),
                    viewport={'width': 1920, 'height': 1080}
                )
                page = await context.new_page()
                
                # 登录
                if not await self.login_if_needed(page, shop):
                    await browser.close()
                    return CollectedData(
                        shop_id=shop.shop_id,
                        platform=shop.platform,
                        timestamp=datetime.now(),
                        metrics={},
                        success=False,
                        error_message="登录失败"
                    )
                
                # 访问门店页面
                self.logger.info(f"访问门店页面: {shop.url}")
                await page.goto(shop.url)
                await self.safe_wait(2000, 5000)
                
                # 模拟人类浏览行为
                await page.mouse.move(100, 100)
                await self.safe_wait(500, 1500)
                await page.mouse.move(200, 200)
                await self.safe_wait(500, 1500)
                
                # 滚动页面
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight / 3)")
                await self.safe_wait(1000, 2000)
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight * 2 / 3)")
                await self.safe_wait(1000, 2000)
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                await self.safe_wait(1000, 2000)
                
                # 提取数据（这里需要根据实际页面结构调整选择器）
                metrics = {}
                
                # 评分
                try:
                    rating_element = await page.query_selector('.score .num')
                    if rating_element:
                        rating = await rating_element.text_content()
                        metrics['rating'] = float(rating.strip()) if rating else None
                except:
                    metrics['rating'] = None
                
                # 评论数
                try:
                    review_element = await page.query_selector('.review .count')
                    if review_element:
                        review_count = await review_element.text_content()
                        metrics['review_count'] = int(review_count.strip()) if review_count else None
                except:
                    metrics['review_count'] = None
                
                # 门店排名
                try:
                    rank_element = await page.query_selector('.rank .num')
                    if rank_element:
                        rank = await rank_element.text_content()
                        metrics['rank'] = rank.strip() if rank else None
                except:
                    metrics['rank'] = None
                
                # 截取页面截图（用于调试）
                screenshot = await page.screenshot()
                
                await browser.close()
                
                return CollectedData(
                    shop_id=shop.shop_id,
                    platform=shop.platform,
                    timestamp=datetime.now(),
                    metrics=metrics,
                    raw_data=str(screenshot[:500]),  # 只保存部分数据
                    success=True
                )
                
        except Exception as e:
            self.logger.error(f"采集失败: {e}")
            return CollectedData(
                shop_id=shop.shop_id,
                platform=shop.platform,
                timestamp=datetime.now(),
                metrics={},
                success=False,
                error_message=str(e)
            )

class MeituanCollector(DataCollector):
    """美团采集器"""
    
    def __init__(self):
        config = PlatformConfig(
            name="meituan",
            url="https://www.meituan.com",
            requires_login=False,
            request_interval=3,
            max_retries=3
        )
        super().__init__(config)
    
    async def collect(self, shop: ShopInfo) -> CollectedData:
        """采集美团数据"""
        # 实现美团数据采集逻辑
        # 由于美团可能也有反爬措施，需要类似策略
        pass

class CollectorFactory:
    """采集器工厂"""
    
    @staticmethod
    def create_collector(platform: str) -> Optional[DataCollector]:
        """创建采集器实例"""
        collectors = {
            "dianping": DianPingCollector,
            "meituan": MeituanCollector,
            # 可以添加更多平台
        }
        
        collector_class = collectors.get(platform.lower())
        if collector_class:
            return collector_class()
        return None

async def test_collector():
    """测试采集器"""
    # 创建测试门店
    test_shop = ShopInfo(
        shop_id="test001",
        name="测试门店",
        platform="dianping",
        url="https://www.dianping.com/shop/test123",
        credentials={
            "username": "test_user",
            "password": "test_pass"
        }
    )
    
    # 创建采集器
    collector = CollectorFactory.create_collector("dianping")
    if collector:
        result = await collector.collect(test_shop)
        print(f"采集结果: {result}")
        return result
    else:
        print("不支持的平台")
        return None

if __name__ == "__main__":
    # 运行测试
    asyncio.run(test_collector())