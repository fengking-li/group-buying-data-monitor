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
    
    async def login_if_needed(self, page, shop: ShopInfo) -> bool:
        """如果需要，执行登录操作"""
        if not shop.credentials or not self.config.requires_login:
            return True
        
        self.logger.info(f"尝试登录 {shop.platform} 平台")
        
        try:
            # 根据平台选择登录策略
            if shop.platform == "dianping":
                return await self.dianping_login(page, shop.credentials)
            elif shop.platform == "douyin":
                return await self.douyin_login(page, shop.credentials)
            else:
                self.logger.warning(f"未实现 {shop.platform} 平台的登录逻辑")
                return False
        except Exception as e:
            self.logger.error(f"登录过程异常: {e}")
            return False
    
    async def dianping_login(self, page, credentials: Dict[str, str]) -> bool:
        """大众点评登录"""
        try:
            await page.goto("https://account.dianping.com/login")
            await self.safe_wait(2000, 3000)
            
            # 输入用户名
            username_input = await page.query_selector('#username')
            if username_input:
                await username_input.fill(credentials.get('username', ''))
                await self.safe_wait(500, 1000)
            
            # 输入密码
            password_input = await page.query_selector('#password')
            if password_input:
                await password_input.fill(credentials.get('password', ''))
                await self.safe_wait(500, 1000)
            
            # 点击登录按钮
            login_button = await page.query_selector('.login-btn, .submit-btn')
            if login_button:
                await login_button.click()
                await self.safe_wait(3000, 5000)
            
            # 检查登录是否成功
            current_url = page.url
            if 'account.dianping.com' not in current_url:
                self.logger.info("大众点评登录成功")
                return True
            else:
                self.logger.warning("大众点评登录可能失败")
                return False
                
        except Exception as e:
            self.logger.error(f"大众点评登录异常: {e}")
            return False
    
    async def douyin_login(self, page, credentials: Dict[str, str]) -> bool:
        """抖音登录"""
        try:
            await page.goto("https://www.douyin.com/login")
            await self.safe_wait(2000, 3000)
            
            # 抖音可能有多种登录方式，这里简化处理
            # 等待页面加载
            await self.safe_wait(3000, 5000)
            
            # 检查是否已经登录（通过cookie等）
            cookies = await page.context.cookies()
            for cookie in cookies:
                if 'session' in cookie['name'].lower() or 'token' in cookie['name'].lower():
                    self.logger.info("抖音可能已登录")
                    return True
            
            self.logger.warning("抖音登录需要手动处理（验证码等）")
            return False
            
        except Exception as e:
            self.logger.error(f"抖音登录异常: {e}")
            return False
    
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
        start_time = datetime.now()
        
        try:
            if not PLAYWRIGHT_AVAILABLE:
                raise RuntimeError("Playwright不可用，无法采集美团数据")
            
            async with async_playwright() as p:
                # 启动浏览器
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=self.get_random_user_agent(),
                    viewport={'width': 1920, 'height': 1080}
                )
                page = await context.new_page()
                
                # 访问门店页面
                self.logger.info(f"访问美团门店页面: {shop.url}")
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
                    # 美团评分通常有多个元素，尝试常见选择器
                    rating_selectors = [
                        '.score .num',
                        '.rate-num',
                        '.score-num',
                        '[class*="score"]',
                        '[class*="rating"]'
                    ]
                    
                    rating = None
                    for selector in rating_selectors:
                        rating_element = await page.query_selector(selector)
                        if rating_element:
                            rating_text = await rating_element.text_content()
                            if rating_text:
                                # 提取数字
                                import re
                                numbers = re.findall(r'\d+\.?\d*', rating_text)
                                if numbers:
                                    rating = float(numbers[0])
                                    break
                    
                    metrics['rating'] = rating
                except:
                    metrics['rating'] = None
                
                # 评论数
                try:
                    review_selectors = [
                        '.review-count',
                        '.comment-num',
                        '[class*="review"]',
                        '[class*="comment"]'
                    ]
                    
                    review_count = None
                    for selector in review_selectors:
                        review_element = await page.query_selector(selector)
                        if review_element:
                            review_text = await review_element.text_content()
                            if review_text:
                                # 提取数字
                                import re
                                numbers = re.findall(r'\d+', review_text)
                                if numbers:
                                    review_count = int(numbers[0])
                                    break
                    
                    metrics['review_count'] = review_count
                except:
                    metrics['review_count'] = None
                
                # 月销量
                try:
                    sales_selectors = [
                        '.month-sales',
                        '.sales-num',
                        '[class*="sales"]',
                        '[class*="volume"]'
                    ]
                    
                    monthly_sales = None
                    for selector in sales_selectors:
                        sales_element = await page.query_selector(selector)
                        if sales_element:
                            sales_text = await sales_element.text_content()
                            if sales_text:
                                # 提取数字
                                import re
                                numbers = re.findall(r'\d+', sales_text)
                                if numbers:
                                    monthly_sales = int(numbers[0])
                                    break
                    
                    metrics['monthly_sales'] = monthly_sales
                except:
                    metrics['monthly_sales'] = None
                
                # 门店名称
                try:
                    name_element = await page.query_selector('.shop-name, [class*="name"]')
                    if name_element:
                        shop_name = await name_element.text_content()
                        metrics['shop_name'] = shop_name.strip() if shop_name else None
                except:
                    metrics['shop_name'] = None
                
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
            self.logger.error(f"美团采集失败: {e}")
            return CollectedData(
                shop_id=shop.shop_id,
                platform=shop.platform,
                timestamp=datetime.now(),
                metrics={},
                success=False,
                error_message=str(e)
            )

class ElemeCollector(DataCollector):
    """饿了么采集器"""
    
    def __init__(self):
        config = PlatformConfig(
            name="eleme",
            url="https://www.ele.me",
            requires_login=False,
            request_interval=3,
            max_retries=3
        )
        super().__init__(config)
    
    async def collect(self, shop: ShopInfo) -> CollectedData:
        """采集饿了么数据"""
        start_time = datetime.now()
        
        try:
            if not PLAYWRIGHT_AVAILABLE:
                raise RuntimeError("Playwright不可用，无法采集饿了么数据")
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=self.get_random_user_agent(),
                    viewport={'width': 1920, 'height': 1080}
                )
                page = await context.new_page()
                
                self.logger.info(f"访问饿了么门店页面: {shop.url}")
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
                
                metrics = {}
                
                # 评分
                try:
                    rating_selectors = ['.rating', '.score', '[class*="rating"]', '[class*="score"]']
                    rating = None
                    for selector in rating_selectors:
                        rating_element = await page.query_selector(selector)
                        if rating_element:
                            rating_text = await rating_element.text_content()
                            if rating_text:
                                import re
                                numbers = re.findall(r'\d+\.?\d*', rating_text)
                                if numbers:
                                    rating = float(numbers[0])
                                    break
                    metrics['rating'] = rating
                except:
                    metrics['rating'] = None
                
                # 月销量
                try:
                    sales_selectors = ['.month-sales', '.sales', '[class*="sales"]']
                    monthly_sales = None
                    for selector in sales_selectors:
                        sales_element = await page.query_selector(selector)
                        if sales_element:
                            sales_text = await sales_element.text_content()
                            if sales_text:
                                import re
                                numbers = re.findall(r'\d+', sales_text)
                                if numbers:
                                    monthly_sales = int(numbers[0])
                                    break
                    metrics['monthly_sales'] = monthly_sales
                except:
                    metrics['monthly_sales'] = None
                
                # 起送价和配送费
                try:
                    # 尝试查找价格信息
                    price_selectors = ['.price', '.fee', '[class*="price"]']
                    for selector in price_selectors:
                        price_elements = await page.query_selector_all(selector)
                        for elem in price_elements:
                            text = await elem.text_content()
                            if text and ('起送' in text or '配送' in text):
                                import re
                                numbers = re.findall(r'\d+', text)
                                if numbers:
                                    if '起送' in text:
                                        metrics['min_order_price'] = int(numbers[0])
                                    elif '配送' in text:
                                        metrics['delivery_fee'] = int(numbers[0])
                except:
                    pass
                
                screenshot = await page.screenshot()
                await browser.close()
                
                return CollectedData(
                    shop_id=shop.shop_id,
                    platform=shop.platform,
                    timestamp=datetime.now(),
                    metrics=metrics,
                    raw_data=str(screenshot[:500]),
                    success=True
                )
                
        except Exception as e:
            self.logger.error(f"饿了么采集失败: {e}")
            return CollectedData(
                shop_id=shop.shop_id,
                platform=shop.platform,
                timestamp=datetime.now(),
                metrics={},
                success=False,
                error_message=str(e)
            )

class GaodeCollector(DataCollector):
    """高德地图采集器"""
    
    def __init__(self):
        config = PlatformConfig(
            name="gaode",
            url="https://www.amap.com",
            requires_login=False,
            request_interval=5,
            max_retries=3
        )
        super().__init__(config)
    
    async def collect(self, shop: ShopInfo) -> CollectedData:
        """采集高德地图数据"""
        start_time = datetime.now()
        
        try:
            if not PLAYWRIGHT_AVAILABLE:
                raise RuntimeError("Playwright不可用，无法采集高德数据")
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=self.get_random_user_agent(),
                    viewport={'width': 1920, 'height': 1080}
                )
                page = await context.new_page()
                
                self.logger.info(f"访问高德地图门店页面: {shop.url}")
                await page.goto(shop.url)
                await self.safe_wait(2000, 5000)
                
                # 模拟人类浏览行为
                await page.mouse.move(100, 100)
                await self.safe_wait(500, 1500)
                await page.mouse.move(200, 200)
                await self.safe_wait(500, 1500)
                
                metrics = {}
                
                # 评分
                try:
                    rating_element = await page.query_selector('.rate, .score, [class*="rating"]')
                    if rating_element:
                        rating_text = await rating_element.text_content()
                        if rating_text:
                            import re
                            numbers = re.findall(r'\d+\.?\d*', rating_text)
                            if numbers:
                                metrics['rating'] = float(numbers[0])
                except:
                    metrics['rating'] = None
                
                # 评论数
                try:
                    review_element = await page.query_selector('.review-count, .comment-num, [class*="review"]')
                    if review_element:
                        review_text = await review_element.text_content()
                        if review_text:
                            import re
                            numbers = re.findall(r'\d+', review_text)
                            if numbers:
                                metrics['review_count'] = int(numbers[0])
                except:
                    metrics['review_count'] = None
                
                # 地址信息
                try:
                    address_element = await page.query_selector('.address, [class*="address"]')
                    if address_element:
                        address_text = await address_element.text_content()
                        metrics['address'] = address_text.strip() if address_text else None
                except:
                    metrics['address'] = None
                
                screenshot = await page.screenshot()
                await browser.close()
                
                return CollectedData(
                    shop_id=shop.shop_id,
                    platform=shop.platform,
                    timestamp=datetime.now(),
                    metrics=metrics,
                    raw_data=str(screenshot[:500]),
                    success=True
                )
                
        except Exception as e:
            self.logger.error(f"高德地图采集失败: {e}")
            return CollectedData(
                shop_id=shop.shop_id,
                platform=shop.platform,
                timestamp=datetime.now(),
                metrics={},
                success=False,
                error_message=str(e)
            )

class DouyinCollector(DataCollector):
    """抖音采集器"""
    
    def __init__(self):
        config = PlatformConfig(
            name="douyin",
            url="https://www.douyin.com",
            requires_login=True,
            login_url="https://www.douyin.com/login",
            request_interval=5,
            max_retries=3
        )
        super().__init__(config)
    
    async def collect(self, shop: ShopInfo) -> CollectedData:
        """采集抖音数据"""
        start_time = datetime.now()
        
        try:
            if not PLAYWRIGHT_AVAILABLE:
                raise RuntimeError("Playwright不可用，无法采集抖音数据")
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                context = await browser.new_context(
                    user_agent=self.get_random_user_agent(),
                    viewport={'width': 1920, 'height': 1080}
                )
                page = await context.new_page()
                
                # 登录（如果需要）
                if shop.credentials:
                    await self.login_if_needed(page, shop)
                
                self.logger.info(f"访问抖音门店页面: {shop.url}")
                await page.goto(shop.url)
                await self.safe_wait(3000, 6000)  # 抖音加载较慢
                
                # 模拟滚动（抖音是短视频平台）
                for _ in range(3):
                    await page.mouse.wheel(0, 500)
                    await self.safe_wait(1000, 2000)
                
                metrics = {}
                
                # 粉丝数
                try:
                    fans_element = await page.query_selector('.fans-count, [class*="fans"]')
                    if fans_element:
                        fans_text = await fans_element.text_content()
                        if fans_text:
                            import re
                            # 处理"10万"这样的中文单位
                            fans_text = fans_text.strip()
                            if '万' in fans_text:
                                num = re.findall(r'\d+\.?\d*', fans_text)
                                if num:
                                    metrics['fans_count'] = int(float(num[0]) * 10000)
                            else:
                                numbers = re.findall(r'\d+', fans_text)
                                if numbers:
                                    metrics['fans_count'] = int(numbers[0])
                except:
                    metrics['fans_count'] = None
                
                # 点赞数
                try:
                    likes_element = await page.query_selector('.likes-count, [class*="like"]')
                    if likes_element:
                        likes_text = await likes_element.text_content()
                        if likes_text:
                            import re
                            if '万' in likes_text:
                                num = re.findall(r'\d+\.?\d*', likes_text)
                                if num:
                                    metrics['likes_count'] = int(float(num[0]) * 10000)
                            else:
                                numbers = re.findall(r'\d+', likes_text)
                                if numbers:
                                    metrics['likes_count'] = int(numbers[0])
                except:
                    metrics['likes_count'] = None
                
                # 商品销量（如果是抖音店铺）
                try:
                    sales_element = await page.query_selector('.sales-count, [class*="sales"]')
                    if sales_element:
                        sales_text = await sales_element.text_content()
                        if sales_text:
                            import re
                            if '万' in sales_text:
                                num = re.findall(r'\d+\.?\d*', sales_text)
                                if num:
                                    metrics['product_sales'] = int(float(num[0]) * 10000)
                            else:
                                numbers = re.findall(r'\d+', sales_text)
                                if numbers:
                                    metrics['product_sales'] = int(numbers[0])
                except:
                    metrics['product_sales'] = None
                
                screenshot = await page.screenshot()
                await browser.close()
                
                return CollectedData(
                    shop_id=shop.shop_id,
                    platform=shop.platform,
                    timestamp=datetime.now(),
                    metrics=metrics,
                    raw_data=str(screenshot[:500]),
                    success=True
                )
                
        except Exception as e:
            self.logger.error(f"抖音采集失败: {e}")
            return CollectedData(
                shop_id=shop.shop_id,
                platform=shop.platform,
                timestamp=datetime.now(),
                metrics={},
                success=False,
                error_message=str(e)
            )

class CollectorFactory:
    """采集器工厂"""
    
    @staticmethod
    def create_collector(platform: str) -> Optional[DataCollector]:
        """创建采集器实例"""
        collectors = {
            "dianping": DianPingCollector,
            "meituan": MeituanCollector,
            "eleme": ElemeCollector,
            "gaode": GaodeCollector,
            "douyin": DouyinCollector,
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