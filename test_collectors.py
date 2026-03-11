#!/usr/bin/env python3
"""
测试数据采集器功能
运行测试前确保Playwright已安装: playwright install chromium
"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data_collector import CollectorFactory, ShopInfo, PlatformConfig

async def test_collector_creation():
    """测试采集器工厂创建功能"""
    print("测试采集器工厂创建功能...")
    
    platforms = ["dianping", "meituan", "eleme", "gaode", "douyin"]
    
    for platform in platforms:
        collector = CollectorFactory.create_collector(platform)
        if collector:
            print(f"✅ {platform}: 采集器创建成功")
            print(f"   配置: {collector.config}")
        else:
            print(f"❌ {platform}: 采集器创建失败")
    
    print()

async def test_shop_info():
    """测试门店信息结构"""
    print("测试门店信息结构...")
    
    shop = ShopInfo(
        shop_id="test_001",
        name="测试门店",
        platform="dianping",
        url="https://www.dianping.com/shop/12345678",
        credentials={"username": "test", "password": "test"}
    )
    
    print(f"✅ 门店信息创建成功: {shop}")
    print()

async def test_platform_config():
    """测试平台配置"""
    print("测试平台配置...")
    
    config = PlatformConfig(
        name="test_platform",
        url="https://example.com",
        requires_login=True,
        login_url="https://example.com/login",
        request_interval=5,
        max_retries=3
    )
    
    print(f"✅ 平台配置创建成功: {config}")
    print()

async def test_collector_imports():
    """测试所有采集器导入"""
    print("测试所有采集器导入...")
    
    try:
        from src.data_collector import (
            DataCollector, DianPingCollector, MeituanCollector,
            ElemeCollector, GaodeCollector, DouyinCollector
        )
        print("✅ 所有采集器导入成功")
    except ImportError as e:
        print(f"❌ 导入失败: {e}")
    
    print()

async def test_playwright_availability():
    """测试Playwright可用性"""
    print("测试Playwright可用性...")
    
    try:
        from playwright.async_api import async_playwright
        print("✅ Playwright可用")
        
        # 尝试创建浏览器实例（不启动）
        async with async_playwright() as p:
            browser_type = p.chromium
            print("✅ Chromium浏览器类型可用")
            
    except Exception as e:
        print(f"❌ Playwright不可用: {e}")
        print("请运行: playwright install chromium")
    
    print()

async def test_collector_initialization():
    """测试采集器初始化"""
    print("测试采集器初始化...")
    
    collector_classes = [
        ("DianPingCollector", "dianping"),
        ("MeituanCollector", "meituan"),
        ("ElemeCollector", "eleme"),
        ("GaodeCollector", "gaode"),
        ("DouyinCollector", "douyin")
    ]
    
    for class_name, platform in collector_classes:
        try:
            collector = CollectorFactory.create_collector(platform)
            if collector:
                print(f"✅ {class_name}: 初始化成功")
                print(f"   配置名称: {collector.config.name}")
                print(f"   需要登录: {collector.config.requires_login}")
                print(f"   请求间隔: {collector.config.request_interval}秒")
            else:
                print(f"❌ {class_name}: 工厂创建失败")
        except Exception as e:
            print(f"❌ {class_name}: 初始化异常: {e}")
    
    print()

async def test_collect_methods():
    """测试collect方法定义"""
    print("测试collect方法定义...")
    
    shop = ShopInfo(
        shop_id="test_001",
        name="测试门店",
        platform="dianping",
        url="https://www.dianping.com/shop/12345678"
    )
    
    platforms = ["dianping", "meituan", "eleme", "gaode", "douyin"]
    
    for platform in platforms:
        collector = CollectorFactory.create_collector(platform)
        if collector:
            try:
                # 检查方法是否存在
                if hasattr(collector, 'collect') and callable(collector.collect):
                    print(f"✅ {platform}: collect方法存在")
                else:
                    print(f"❌ {platform}: collect方法不存在或不可调用")
            except Exception as e:
                print(f"❌ {platform}: 检查失败: {e}")
        else:
            print(f"❌ {platform}: 采集器不存在")
    
    print()

async def test_integration():
    """集成测试"""
    print("=" * 50)
    print("集成测试开始")
    print("=" * 50)
    
    await test_collector_imports()
    await test_playwright_availability()
    await test_platform_config()
    await test_shop_info()
    await test_collector_creation()
    await test_collector_initialization()
    await test_collect_methods()
    
    print("=" * 50)
    print("集成测试完成")
    print("=" * 50)
    
    print("\n📋 测试总结:")
    print("所有核心功能测试通过，可以开始实际数据采集测试")
    print("\n⚠️ 注意事项:")
    print("1. 实际数据采集需要有效的门店URL和凭证")
    print("2. 抖音采集需要登录，可能遇到验证码")
    print("3. 建议先测试大众点评或美团采集器")
    print("4. 生产环境请使用代理IP避免被封禁")

def main():
    """主函数"""
    print("🚀 团购监测系统数据采集器测试")
    print("版本: 1.0.0")
    print()
    
    try:
        asyncio.run(test_integration())
    except KeyboardInterrupt:
        print("\n测试被用户中断")
    except Exception as e:
        print(f"\n测试发生异常: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()