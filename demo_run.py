#!/usr/bin/env python3
"""
团购监测系统演示运行脚本
演示如何启动监控系统和数据采集任务
"""

import asyncio
import sys
import os
import logging
from datetime import datetime

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('demo_run.log')
    ]
)

logger = logging.getLogger(__name__)

async def demo_collector_factory():
    """演示采集器工厂"""
    logger.info("=" * 50)
    logger.info("演示1: 采集器工厂")
    logger.info("=" * 50)
    
    from src.data_collector import CollectorFactory
    
    platforms = ["dianping", "meituan", "eleme", "gaode", "douyin"]
    
    for platform in platforms:
        collector = CollectorFactory.create_collector(platform)
        if collector:
            logger.info(f"✅ {platform}: 创建成功")
            logger.info(f"   配置: {collector.config.name}")
            logger.info(f"   URL: {collector.config.url}")
            logger.info(f"   需要登录: {collector.config.requires_login}")
        else:
            logger.error(f"❌ {platform}: 创建失败")
    
    logger.info("")

async def demo_config_loading():
    """演示配置加载"""
    logger.info("=" * 50)
    logger.info("演示2: 配置加载")
    logger.info("=" * 50)
    
    import json
    
    config_path = "config/config.example.json"
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
            logger.info("✅ 配置文件加载成功")
            logger.info(f"   门店数量: {len(config.get('shops', []))}")
            logger.info(f"   平台配置: {list(config.get('platforms', {}).keys())}")
        except Exception as e:
            logger.error(f"❌ 配置文件加载失败: {e}")
    else:
        logger.warning(f"⚠️ 配置文件不存在: {config_path}")
        logger.info("请复制 config.example.json 为 config.json 并填写实际配置")
    
    logger.info("")

async def demo_scheduler():
    """演示调度器"""
    logger.info("=" * 50)
    logger.info("演示3: 调度器")
    logger.info("=" * 50)
    
    try:
        from src.scheduler import TaskScheduler, TaskType, TimeWindow
        
        # 创建调度器
        scheduler = TaskScheduler()
        
        logger.info("✅ 调度器创建成功")
        logger.info(f"   评价平台: {scheduler.review_platforms}")
        logger.info(f"   外卖平台: {scheduler.food_delivery_platforms}")
        
        # 演示时间窗口
        review_window = TimeWindow.from_string("10:00-20:00")
        logger.info(f"   评价时间窗口: {review_window.start} - {review_window.end}")
        
        lunch_window = TimeWindow.from_string("10:30-12:30")
        logger.info(f"   午餐时间窗口: {lunch_window.start} - {lunch_window.end}")
        
    except Exception as e:
        logger.error(f"❌ 调度器演示失败: {e}")
        import traceback
        traceback.print_exc()
    
    logger.info("")

async def demo_feishu_notifier():
    """演示飞书通知器"""
    logger.info("=" * 50)
    logger.info("演示4: 飞书通知器")
    logger.info("=" * 50)
    
    try:
        from src.feishu_notifier import FeishuNotifier
        
        # 检查环境变量
        webhook = os.environ.get("FEISHU_WEBHOOK_URL")
        if webhook and not webhook.startswith("https://open.feishu.cn/open-apis/bot/v2/hook/YOUR"):
            notifier = FeishuNotifier(webhook)
            logger.info("✅ 飞书通知器创建成功")
            logger.info(f"   Webhook: {webhook[:50]}...")
        else:
            logger.info("ℹ️  飞书通知器: 未配置有效Webhook")
            logger.info("   请在.env文件中设置FEISHU_WEBHOOK_URL环境变量")
    
    except Exception as e:
        logger.error(f"❌ 飞书通知器演示失败: {e}")
    
    logger.info("")

async def demo_monitoring_system():
    """演示完整监控系统"""
    logger.info("=" * 50)
    logger.info("演示5: 完整监控系统")
    logger.info("=" * 50)
    
    try:
        from main import main
        
        logger.info("✅ 主模块导入成功")
        logger.info("   系统架构: 数据采集 + 调度 + 通知 + 监控")
        logger.info("   平台支持: 5个主要平台")
        logger.info("   部署方式: OpenClaw Skill集成 或 独立运行")
        
        # 检查依赖
        import playwright
        logger.info(f"   Playwright版本: {playwright.__version__}")
        
    except Exception as e:
        logger.error(f"❌ 监控系统演示失败: {e}")
    
    logger.info("")

async def demo_openclaw_skill():
    """演示OpenClaw Skill集成"""
    logger.info("=" * 50)
    logger.info("演示6: OpenClaw Skill集成")
    logger.info("=" * 50)
    
    skill_path = "SKILL.md"
    if os.path.exists(skill_path):
        try:
            with open(skill_path, 'r') as f:
                skill_content = f.read()
            
            logger.info("✅ OpenClaw Skill文档存在")
            # 提取基本信息
            import re
            name_match = re.search(r'name:\s*(.+)', skill_content)
            desc_match = re.search(r'description:\s*(.+)', skill_content)
            
            if name_match:
                logger.info(f"   Skill名称: {name_match.group(1)}")
            if desc_match:
                logger.info(f"   Skill描述: {desc_match.group(1)[:100]}...")
            
            # 统计功能点
            functions = re.findall(r'### (.+)', skill_content)
            logger.info(f"   功能模块: {len(functions)}个")
            
        except Exception as e:
            logger.error(f"❌ Skill文档读取失败: {e}")
    else:
        logger.warning(f"⚠️ Skill文档不存在: {skill_path}")
    
    logger.info("")

async def demo_git_status():
    """演示Git状态"""
    logger.info("=" * 50)
    logger.info("演示7: Git仓库状态")
    logger.info("=" * 50)
    
    import subprocess
    
    try:
        # 检查当前分支
        branch_result = subprocess.run(
            ["git", "branch", "--show-current"],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        
        if branch_result.returncode == 0:
            branch = branch_result.stdout.strip()
            logger.info(f"✅ 当前分支: {branch}")
        else:
            logger.warning("⚠️ 无法获取分支信息")
        
        # 检查提交状态
        status_result = subprocess.run(
            ["git", "status", "--short"],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(os.path.abspath(__file__))
        )
        
        if status_result.returncode == 0:
            changes = status_result.stdout.strip().split('\n')
            changes = [c for c in changes if c]
            logger.info(f"   未提交更改: {len(changes)}个文件")
            if changes:
                logger.info("   文件列表:")
                for change in changes[:5]:  # 只显示前5个
                    logger.info(f"     {change}")
                if len(changes) > 5:
                    logger.info(f"     ...还有{len(changes)-5}个文件")
        else:
            logger.warning("⚠️ 无法获取Git状态")
            
    except Exception as e:
        logger.error(f"❌ Git状态检查失败: {e}")
    
    logger.info("")

def print_system_info():
    """打印系统信息"""
    logger.info("=" * 50)
    logger.info("团购监测系统 - 演示运行")
    logger.info("=" * 50)
    logger.info(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Python版本: {sys.version.split()[0]}")
    logger.info(f"工作目录: {os.getcwd()}")
    logger.info("=" * 50)
    logger.info("")

async def main():
    """主函数"""
    print_system_info()
    
    # 运行所有演示
    await demo_collector_factory()
    await demo_config_loading()
    await demo_scheduler()
    await demo_feishu_notifier()
    await demo_monitoring_system()
    await demo_openclaw_skill()
    await demo_git_status()
    
    # 总结
    logger.info("=" * 50)
    logger.info("演示运行完成")
    logger.info("=" * 50)
    logger.info("🎯 系统状态: 准备就绪")
    logger.info("📋 下一步行动:")
    logger.info("  1. 配置 config.json 文件")
    logger.info("  2. 设置 .env 环境变量")
    logger.info("  3. 运行 main.py 启动监控系统")
    logger.info("  4. 或作为OpenClaw Skill集成")
    logger.info("")
    logger.info("🚀 快速开始:")
    logger.info("  python main.py --help")
    logger.info("  python main.py --demo")
    logger.info("")
    logger.info("💡 提示:")
    logger.info("  - 首次运行需要配置平台凭证")
    logger.info("  - 生产环境建议使用代理IP")
    logger.info("  - 定期备份监控数据")
    logger.info("=" * 50)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n演示被用户中断")
    except Exception as e:
        logger.error(f"演示运行异常: {e}")
        import traceback
        traceback.print_exc()