---
name: group-buying-data-monitor
description: 团购+外卖实时数据监测系统。采集美团、饿了么、大众点评、高德地图、抖音等平台数据，通过飞书机器人发送实时通知。使用场景：实时监控团购外卖数据、价格监测、竞品分析、商家运营监控。
---

# 团购+外卖实时数据监测系统技能

## 概述

本技能提供团购和外卖平台的实时数据监测能力，支持美团、饿了么、大众点评、高德地图、抖音等多个平台的数据采集和监控。

## 核心功能

### 数据采集
- **美团**：评分、月销量、评论数、门店信息
- **饿了么**：评分、月销量、起送价、配送费
- **大众点评**：评分、评论数、人均消费、推荐菜
- **高德地图**：评分、评论数、地址信息
- **抖音**：粉丝数、点赞数、商品销量

### 监控能力
- 实时数据采集（支持定时任务）
- 数据变化告警
- 飞书机器人实时通知
- 数据存储和分析

### 系统特性
- 基于Playwright的浏览器自动化
- 反爬虫策略绕过
- 模块化设计，易于扩展
- 完整的错误处理和日志记录

## 快速开始

### 安装依赖
```bash
pip install -r requirements.txt
playwright install chromium
```

### 配置系统
1. 复制配置文件：`cp config/config.example.json config/config.json`
2. 编辑配置文件，设置平台凭证和飞书机器人Webhook
3. 配置监控任务

### 运行监控系统
```bash
python main.py
```

### 作为OpenClaw技能使用
1. 将本技能目录复制到OpenClaw技能目录
2. 在OpenClaw配置中启用本技能
3. 通过OpenClaw命令触发监控任务

## 详细使用指南

### 数据采集器
系统提供以下数据采集器：
- `DianPingCollector` - 大众点评数据采集
- `MeituanCollector` - 美团数据采集
- `ElemeCollector` - 饿了么数据采集
- `GaodeCollector` - 高德地图数据采集
- `DouyinCollector` - 抖音数据采集

### 调度器
内置定时任务调度器，支持：
- 定时数据采集
- 异常重试机制
- 任务状态监控

### 飞书通知器
将监控结果实时发送到飞书群组，支持：
- 数据变化告警
- 系统状态通知
- 错误告警

## 技能集成

### OpenClaw集成
本技能可以作为OpenClaw的扩展技能使用，提供以下能力：

1. **实时数据监控命令**：
   ```bash
   openclaw skill group-buying-data-monitor monitor <平台> <门店ID>
   ```

2. **定时任务管理**：
   ```bash
   openclaw skill group-buying-data-monitor schedule add <任务配置>
   ```

3. **数据查询**：
   ```bash
   openclaw skill group-buying-data-monitor query <平台> <时间范围>
   ```

### 技能配置
在OpenClaw配置文件中添加：
```json
{
  "skills": {
    "group-buying-data-monitor": {
      "enabled": true,
      "configPath": "/path/to/config.json",
      "notification": {
        "feishu": {
          "webhook": "your_webhook_url"
        }
      }
    }
  }
}
```

## 参考文件

- `PROJECT_PLAN.md` - 项目详细规划和架构设计
- `src/data_collector.py` - 数据采集器实现
- `src/scheduler.py` - 任务调度器
- `src/feishu_notifier.py` - 飞书通知器
- `src/config_manager.py` - 配置管理器
- `config/config.example.json` - 配置示例

## 故障排除

### 常见问题
1. **Playwright启动失败**：确保已安装Chromium `playwright install chromium`
2. **登录失败**：检查平台凭证是否正确
3. **数据提取失败**：页面结构可能已更新，需要调整选择器

### 调试模式
启用调试日志：
```bash
python main.py --debug
```

## 性能优化建议
- 调整采集间隔，避免触发反爬机制
- 使用代理IP池应对频繁访问
- 启用数据缓存减少重复采集
- 分布式部署支持大规模监控

---

**技能版本**: 1.0.0  
**最后更新**: 2026-03-11  
**兼容性**: OpenClaw 1.0+  
**许可证**: MIT