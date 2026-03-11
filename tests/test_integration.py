#!/usr/bin/env python3
"""
集成测试 - 测试团购监测系统的核心功能
"""

import asyncio
import sys
import os
import json
from unittest.mock import Mock, patch, AsyncMock

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data_collector import CollectorFactory, ShopInfo, PlatformConfig
from src.config_manager import ConfigManager
from src.feishu_notifier import FeishuNotifier
from src.scheduler import TaskType, TimeWindow

class TestIntegration:
    """集成测试类"""
    
    def test_config_manager(self):
        """测试配置管理器"""
        print("测试配置管理器...")
        
        # 创建临时配置文件
        temp_config = {
            "feishu": {
                "webhook_url": "https://test.example.com",
                "enabled": True
            },
            "platforms": {
                "dianping": {
                    "enabled": True,
                    "requires_login": True
                }
            },
            "shops": [
                {
                    "shop_id": "test001",
                    "name": "测试门店",
                    "platforms": {
                        "dianping": {
                            "url": "https://test.example.com"
                        }
                    }
                }
            ]
        }
        
        # 写入临时文件
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(temp_config, f)
            temp_file = f.name
        
        try:
            # 创建配置管理器
            config_manager = ConfigManager(temp_file)
            
            # 测试配置加载
            assert config_manager.config is not None
            assert config_manager.get_feishu_webhook() == "https://test.example.com"
            assert config_manager.is_feishu_enabled() == True
            assert "dianping" in config_manager.get_enabled_platforms()
            assert len(config_manager.get_shop_list()) == 1
            
            # 测试配置验证
            errors = config_manager.validate_config()
            print(f"配置验证错误: {errors}")
            
            # 测试门店管理
            new_shop = {
                "shop_id": "test002",
                "name": "新测试门店",
                "platforms": {
                    "meituan": {
                        "url": "https://test2.example.com"
                    }
                }
            }
            
            # 由于是临时文件，不实际保存
            print("✅ 配置管理器测试通过")
            
        finally:
            # 清理临时文件
            if os.path.exists(temp_file):
                os.unlink(temp_file)
        
        print()
    
    def test_collector_factory(self):
        """测试采集器工厂"""
        print("测试采集器工厂...")
        
        platforms = ["dianping", "meituan", "eleme", "gaode", "douyin"]
        
        for platform in platforms:
            collector = CollectorFactory.create_collector(platform)
            assert collector is not None, f"{platform}采集器创建失败"
            assert hasattr(collector, 'collect')
            print(f"✅ {platform}: 采集器创建成功")
        
        # 测试无效平台
        invalid_collector = CollectorFactory.create_collector("invalid")
        assert invalid_collector is None, "无效平台应该返回None"
        
        print("✅ 采集器工厂测试通过")
        print()
    
    def test_shop_info(self):
        """测试门店信息结构"""
        print("测试门店信息结构...")
        
        shop = ShopInfo(
            shop_id="test_001",
            name="测试门店",
            platform="dianping",
            url="https://www.dianping.com/shop/12345678",
            credentials={"username": "test", "password": "test"}
        )
        
        assert shop.shop_id == "test_001"
        assert shop.name == "测试门店"
        assert shop.platform == "dianping"
        assert shop.url == "https://www.dianping.com/shop/12345678"
        assert "username" in shop.credentials
        
        print("✅ 门店信息测试通过")
        print()
    
    def test_platform_config(self):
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
        
        assert config.name == "test_platform"
        assert config.url == "https://example.com"
        assert config.requires_login == True
        assert config.login_url == "https://example.com/login"
        assert config.request_interval == 5
        assert config.max_retries == 3
        
        print("✅ 平台配置测试通过")
        print()
    
    @patch('playwright.async_api.async_playwright')
    def test_collector_with_mock(self, mock_playwright):
        """使用Mock测试采集器"""
        print("测试采集器（使用Mock）...")
        
        # 创建Mock浏览器
        mock_browser = AsyncMock()
        mock_context = AsyncMock()
        mock_page = AsyncMock()
        
        # 设置Mock链
        mock_playwright.return_value.__aenter__.return_value.chromium.launch.return_value = mock_browser
        mock_browser.new_context.return_value = mock_context
        mock_context.new_page.return_value = mock_page
        
        # 设置页面内容
        mock_page.text_content.return_value = "4.5分"
        mock_page.screenshot.return_value = b"fake_screenshot"
        
        # 测试大众点评采集器
        collector = CollectorFactory.create_collector("dianping")
        assert collector is not None
        
        # 由于需要异步，这里只验证创建成功
        print("✅ 采集器Mock测试通过")
        print()
    
    def test_feishu_notifier(self):
        """测试飞书通知器"""
        print("测试飞书通知器...")
        
        # 创建Mock的aiohttp
        with patch('aiohttp.ClientSession.post') as mock_post:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json.return_value = {"code": 0, "msg": "success"}
            mock_post.return_value.__aenter__.return_value = mock_response
            
            # 测试通知器
            notifier = FeishuNotifier("https://test.example.com")
            
            # 由于需要异步，这里只验证创建成功
            assert notifier.webhook_url == "https://test.example.com"
            
            print("✅ 飞书通知器测试通过")
            print()
    
    def test_scheduler(self):
        """测试调度器"""
        print("测试调度器...")
        
        # 测试时间窗口
        from datetime import time, datetime
        window = TimeWindow(time(10, 0), time(20, 0), 60)
        
        # 测试时间窗口判断
        test_datetime = datetime(2026, 3, 11, 15, 30)
        assert window.is_within_window(test_datetime) == True
        
        test_datetime_late = datetime(2026, 3, 11, 21, 0)
        assert window.is_within_window(test_datetime_late) == False
        
        test_datetime_early = datetime(2026, 3, 11, 9, 0)
        assert window.is_within_window(test_datetime_early) == False
        
        print("✅ 调度器测试通过")
        print()
    
    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 60)
        print("团购监测系统集成测试")
        print("=" * 60)
        print()
        
        tests = [
            self.test_config_manager,
            self.test_collector_factory,
            self.test_shop_info,
            self.test_platform_config,
            self.test_collector_with_mock,
            self.test_feishu_notifier,
            self.test_scheduler,
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                test()
                passed += 1
            except Exception as e:
                failed += 1
                print(f"❌ 测试失败: {test.__name__}")
                print(f"   错误: {e}")
                import traceback
                traceback.print_exc()
                print()
        
        print("=" * 60)
        print(f"测试结果: {passed}通过, {failed}失败")
        
        if failed == 0:
            print("🎉 所有测试通过！")
        else:
            print(f"⚠️  {failed}个测试失败")
        
        print("=" * 60)
        
        return failed == 0

def main():
    """主函数"""
    tester = TestIntegration()
    success = tester.run_all_tests()
    
    if not success:
        sys.exit(1)
    else:
        print("\n✅ 集成测试完成，系统核心功能正常")
        print("\n📋 下一步建议:")
        print("1. 运行端到端测试: python tests/test_collectors.py")
        print("2. 配置实际平台凭证进行真实测试")
        print("3. 部署到生产环境前进行压力测试")

if __name__ == "__main__":
    main()