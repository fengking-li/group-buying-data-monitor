#!/usr/bin/env python3
"""
配置管理器
加载和管理系统配置
"""

import json
import logging
import os
from typing import Dict, List, Any, Optional

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = "config/config.json"):
        self.config_file = config_file
        self.logger = logging.getLogger("ConfigManager")
        self.config = self.load_config()
    
    def load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            "feishu": {
                "webhook_url": "",
                "enabled": False,
                "at_users": [],
                "at_all": False
            },
            "platforms": {
                "dianping": {
                    "enabled": True,
                    "requires_login": True,
                    "login_url": "https://account.dianping.com/login",
                    "request_interval": 10,
                    "max_retries": 5
                },
                "meituan": {
                    "enabled": True,
                    "requires_login": False,
                    "request_interval": 3,
                    "max_retries": 3
                },
                "eleme": {
                    "enabled": True,
                    "requires_login": False,
                    "request_interval": 3,
                    "max_retries": 3
                },
                "gaode": {
                    "enabled": True,
                    "requires_login": False,
                    "request_interval": 5,
                    "max_retries": 3
                },
                "douyin": {
                    "enabled": True,
                    "requires_login": True,
                    "request_interval": 5,
                    "max_retries": 3
                }
            },
            "scheduler": {
                "review_platforms": ["dianping", "douyin", "gaode"],
                "food_delivery_platforms": ["meituan", "eleme"],
                "review_window": "10:00-20:00",
                "review_interval_hours": 2,
                "lunch_window": "10:30-12:30",
                "dinner_window": "17:00-19:00",
                "food_interval_minutes": 30
            },
            "shops": [],
            "storage": {
                "type": "sqlite",
                "database_path": "data/monitoring.db"
            },
            "logging": {
                "level": "INFO",
                "file": "logs/monitoring.log",
                "max_size_mb": 10,
                "backup_count": 5
            },
            "monitoring": {
                "health_check_interval_minutes": 5,
                "alert_on_failure": True,
                "alert_threshold": 3
            }
        }
        
        # 如果配置文件存在，则加载并合并
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                
                # 深度合并配置
                merged_config = self.deep_merge(default_config, user_config)
                self.logger.info(f"配置文件加载成功: {self.config_file}")
                return merged_config
                
            except json.JSONDecodeError as e:
                self.logger.error(f"配置文件格式错误: {e}")
                self.logger.warning("使用默认配置")
                return default_config
            except Exception as e:
                self.logger.error(f"加载配置文件失败: {e}")
                self.logger.warning("使用默认配置")
                return default_config
        else:
            self.logger.warning(f"配置文件不存在: {self.config_file}")
            self.logger.info("使用默认配置")
            return default_config
    
    def deep_merge(self, base: Dict, update: Dict) -> Dict:
        """深度合并两个字典"""
        result = base.copy()
        
        for key, value in update.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.deep_merge(result[key], value)
            else:
                result[key] = value
        
        return result
    
    def save_config(self, config: Optional[Dict[str, Any]] = None) -> bool:
        """保存配置文件"""
        if config is None:
            config = self.config
        
        try:
            # 确保配置目录存在
            config_dir = os.path.dirname(self.config_file)
            if config_dir and not os.path.exists(config_dir):
                os.makedirs(config_dir)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"配置文件保存成功: {self.config_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"保存配置文件失败: {e}")
            return False
    
    def get_feishu_webhook(self) -> str:
        """获取飞书Webhook URL"""
        return self.config.get("feishu", {}).get("webhook_url", "")
    
    def is_feishu_enabled(self) -> bool:
        """检查飞书是否启用"""
        return self.config.get("feishu", {}).get("enabled", False)
    
    def get_enabled_platforms(self) -> List[str]:
        """获取启用的平台列表"""
        platforms = []
        for platform, settings in self.config.get("platforms", {}).items():
            if settings.get("enabled", False):
                platforms.append(platform)
        return platforms
    
    def get_platform_config(self, platform: str) -> Dict[str, Any]:
        """获取平台配置"""
        return self.config.get("platforms", {}).get(platform, {})
    
    def get_shop_list(self) -> List[Dict[str, Any]]:
        """获取门店列表"""
        return self.config.get("shops", [])
    
    def add_shop(self, shop_config: Dict[str, Any]) -> bool:
        """添加门店配置"""
        try:
            shops = self.config.get("shops", [])
            shops.append(shop_config)
            self.config["shops"] = shops
            return self.save_config()
        except Exception as e:
            self.logger.error(f"添加门店失败: {e}")
            return False
    
    def update_shop(self, shop_id: str, shop_config: Dict[str, Any]) -> bool:
        """更新门店配置"""
        try:
            shops = self.config.get("shops", [])
            for i, shop in enumerate(shops):
                if shop.get("shop_id") == shop_id:
                    shops[i] = shop_config
                    self.config["shops"] = shops
                    return self.save_config()
            
            self.logger.warning(f"门店不存在: {shop_id}")
            return False
        except Exception as e:
            self.logger.error(f"更新门店失败: {e}")
            return False
    
    def delete_shop(self, shop_id: str) -> bool:
        """删除门店配置"""
        try:
            shops = self.config.get("shops", [])
            filtered_shops = [shop for shop in shops if shop.get("shop_id") != shop_id]
            
            if len(filtered_shops) < len(shops):
                self.config["shops"] = filtered_shops
                return self.save_config()
            else:
                self.logger.warning(f"门店不存在: {shop_id}")
                return False
        except Exception as e:
            self.logger.error(f"删除门店失败: {e}")
            return False
    
    def get_scheduler_config(self) -> Dict[str, Any]:
        """获取调度器配置"""
        return self.config.get("scheduler", {})
    
    def get_storage_config(self) -> Dict[str, Any]:
        """获取存储配置"""
        return self.config.get("storage", {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        return self.config.get("logging", {})
    
    def get_monitoring_config(self) -> Dict[str, Any]:
        """获取监控配置"""
        return self.config.get("monitoring", {})
    
    def validate_config(self) -> List[str]:
        """验证配置有效性，返回错误列表"""
        errors = []
        
        # 检查飞书配置
        feishu_config = self.config.get("feishu", {})
        if feishu_config.get("enabled", False):
            webhook_url = feishu_config.get("webhook_url", "")
            if not webhook_url:
                errors.append("飞书已启用但未配置Webhook URL")
            elif not webhook_url.startswith("https://open.feishu.cn/open-apis/bot/v2/hook/"):
                errors.append("飞书Webhook URL格式不正确")
        
        # 检查门店配置
        shops = self.config.get("shops", [])
        for i, shop in enumerate(shops):
            shop_id = shop.get("shop_id")
            if not shop_id:
                errors.append(f"门店 {i+1} 缺少shop_id")
            
            shop_name = shop.get("name")
            if not shop_name:
                errors.append(f"门店 {shop_id or i+1} 缺少name")
            
            platforms = shop.get("platforms", {})
            if not platforms:
                errors.append(f"门店 {shop_id or i+1} 未配置任何平台")
            
            for platform, platform_config in platforms.items():
                url = platform_config.get("url")
                if not url:
                    errors.append(f"门店 {shop_id or i+1} 平台 {platform} 缺少URL")
        
        return errors
    
    def generate_example_config(self) -> str:
        """生成示例配置"""
        example_config = {
            "feishu": {
                "webhook_url": "https://open.feishu.cn/open-apis/bot/v2/hook/YOUR_WEBHOOK_TOKEN",
                "enabled": True,
                "at_users": ["user_id_1", "user_id_2"],
                "at_all": False
            },
            "platforms": {
                "dianping": {
                    "enabled": True,
                    "requires_login": True,
                    "login_url": "https://account.dianping.com/login",
                    "request_interval": 10,
                    "max_retries": 5
                }
            },
            "scheduler": {
                "review_platforms": ["dianping"],
                "food_delivery_platforms": ["meituan"],
                "review_window": "10:00-20:00",
                "review_interval_hours": 2,
                "lunch_window": "10:30-12:30",
                "dinner_window": "17:00-19:00",
                "food_interval_minutes": 30
            },
            "shops": [
                {
                    "shop_id": "shop001",
                    "name": "示例门店",
                    "platforms": {
                        "dianping": {
                            "url": "https://www.dianping.com/shop/12345678",
                            "credentials": {
                                "username": "your_username",
                                "password": "your_password"
                            }
                        }
                    }
                }
            ],
            "storage": {
                "type": "sqlite",
                "database_path": "data/monitoring.db"
            },
            "logging": {
                "level": "INFO",
                "file": "logs/monitoring.log",
                "max_size_mb": 10,
                "backup_count": 5
            },
            "monitoring": {
                "health_check_interval_minutes": 5,
                "alert_on_failure": True,
                "alert_threshold": 3
            }
        }
        
        return json.dumps(example_config, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    # 测试配置管理器
    import sys
    
    logging.basicConfig(level=logging.INFO)
    
    config_file = "config/test_config.json"
    
    # 创建配置管理器
    config_manager = ConfigManager(config_file)
    
    print("当前配置:")
    print(json.dumps(config_manager.config, indent=2, ensure_ascii=False))
    
    print("\n配置验证:")
    errors = config_manager.validate_config()
    if errors:
        print("发现以下错误:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("配置验证通过")
    
    print("\n示例配置:")
    print(config_manager.generate_example_config())
    
    # 测试保存配置
    if config_manager.save_config():
        print(f"\n配置保存成功: {config_file}")
    else:
        print(f"\n配置保存失败")