# 团购+外卖实时数据监测系统

## 项目概述

这是一个用于实时监测团购和外卖平台数据的系统，支持美团、饿了么、大众点评、高德地图、抖音等多个平台的数据采集和监控。系统通过飞书机器人发送实时通知，帮助企业实时掌握市场动态和竞品情况。

## 主要功能

### 📊 数据采集
- **大众点评**：评分、评论数、人均消费、推荐菜
- **美团**：评分、月销量、评论数、门店信息
- **饿了么**：评分、月销量、起送价、配送费
- **高德地图**：评分、评论数、地址信息
- **抖音**：粉丝数、点赞数、商品销量

### 🔔 实时监控
- 定时数据采集（支持自定义时间窗口）
- 数据变化告警（评分下降、销量波动等）
- 异常检测和自动告警
- 飞书机器人实时通知

### 🛠️ 系统特性
- 基于Playwright的浏览器自动化，支持JavaScript渲染页面
- 智能反爬虫策略绕过，支持随机User-Agent和延迟
- 模块化设计，支持多平台扩展
- 完整的错误处理和重试机制
- 详细的日志记录和监控

## 快速开始

### 环境要求
- Python 3.8+
- Node.js（用于Playwright）
- 支持Chromium的Linux/Windows/macOS系统

### 安装步骤

1. **克隆项目**
   ```bash
   git clone https://github.com/yourusername/group-buying-data-monitor.git
   cd group-buying-data-monitor
   ```

2. **安装Python依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **安装Playwright浏览器**
   ```bash
   playwright install chromium
   ```

4. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑.env文件，配置GitHub Token和飞书Webhook
   ```

5. **配置系统**
   ```bash
   cp config/config.example.json config/config.json
   # 编辑config.json，配置平台凭证和门店信息
   ```

6. **运行系统**
   ```bash
   python main.py
   ```

## 项目结构

```
group-buying-data-monitor/
├── main.py                    # 主程序入口
├── requirements.txt           # Python依赖
├── .env.example              # 环境变量示例
├── README.md                 # 本文档
├── SKILL.md                  # OpenClaw技能文档
├── config/
│   ├── config.example.json   # 配置文件示例
│   └── config.json           # 实际配置文件（需创建）
├── src/
│   ├── data_collector.py     # 数据采集器核心模块
│   ├── scheduler.py          # 任务调度器
│   ├── feishu_notifier.py    # 飞书通知器
│   ├── config_manager.py     # 配置管理器
│   └── __init__.py
├── scripts/
│   └── monitor_issue.py      # GitHub Issue监控脚本
├── docs/
│   └── API_REFERENCE.md      # API参考文档
├── tests/
│   ├── test_collectors.py    # 采集器测试
│   └── test_integration.py   # 集成测试
├── logs/                     # 日志目录（自动创建）
├── data/                     # 数据存储目录（自动创建）
└── .gitignore
```

## 详细配置

### 环境变量配置
创建`.env`文件，配置以下变量：
```bash
# GitHub API Token（用于监控和评论）
GITHUB_TOKEN=your_github_token_here

# 飞书机器人Webhook
FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_token

# 数据库配置
DATABASE_URL=sqlite:///data/monitor.db

# 代理配置（可选）
HTTP_PROXY=http://proxy.example.com:8080

# 平台登录凭证（可选）
DIANPING_USERNAME=your_username
DIANPING_PASSWORD=your_password
```

### 系统配置
编辑`config/config.json`，配置以下内容：

1. **飞书配置**：设置Webhook URL和通知选项
2. **平台配置**：启用/禁用平台，设置采集参数
3. **门店配置**：添加需要监控的门店信息
4. **调度配置**：设置监控时间窗口和频率
5. **存储配置**：数据库和日志配置

## 使用示例

### 启动监控系统
```bash
python main.py
```

### 测试数据采集器
```bash
python tests/test_collectors.py
```

### 手动触发数据采集
```python
from src.data_collector import CollectorFactory
from src.config_manager import ConfigManager

# 加载配置
config = ConfigManager().config

# 创建采集器
collector = CollectorFactory.create_collector("dianping")

# 执行采集
import asyncio
async def collect_data():
    shop_info = {
        "shop_id": "test001",
        "platform": "dianping",
        "url": "https://www.dianping.com/shop/12345678"
    }
    result = await collector.collect(shop_info)
    print(result)

asyncio.run(collect_data())
```

## OpenClaw技能集成

本系统可作为OpenClaw技能使用，提供以下命令：

### 安装技能
```bash
openclaw skill install group-buying-data-monitor
```

### 使用技能
```bash
# 查看技能帮助
openclaw skill group-buying-data-monitor --help

# 启动监控
openclaw skill group-buying-data-monitor start

# 添加监控门店
openclaw skill group-buying-data-monitor add-shop --platform dianping --url "https://www.dianping.com/shop/12345678"

# 查看监控状态
openclaw skill group-buying-data-monitor status

# 查看最新数据
openclaw skill group-buying-data-monitor data --platform dianping --hours 24
```

## 监控策略

### 数据采集策略
- **高频监控**：外卖平台（美团、饿了么）每30分钟采集一次
- **中频监控**：评价平台（大众点评、高德地图）每2小时采集一次
- **低频监控**：抖音平台每4小时采集一次

### 时间窗口优化
- 评价监控：10:00-20:00（用户活跃时段）
- 外卖监控：10:30-12:30（午餐）、17:00-19:00（晚餐）
- 夜间休息：00:00-08:00（降低采集频率）

### 反爬虫策略
- 随机User-Agent轮换
- 请求间隔随机化（1-5秒）
- 模拟人类浏览行为（鼠标移动、页面滚动）
- 支持代理IP池

## 故障排除

### 常见问题

1. **Playwright启动失败**
   ```bash
   # 重新安装浏览器
   playwright install chromium
   
   # 检查依赖
   python -c "from playwright.async_api import async_playwright; print('OK')"
   ```

2. **登录失败**
   - 检查平台凭证是否正确
   - 检查是否需要验证码
   - 尝试手动登录获取cookie

3. **数据提取失败**
   - 检查页面结构是否变化
   - 调整CSS选择器
   - 启用调试模式查看页面截图

4. **通知发送失败**
   - 检查飞书Webhook URL是否正确
   - 检查网络连接
   - 查看日志文件中的错误信息

### 调试模式
启用调试日志：
```bash
python main.py --debug
```

查看详细日志：
```bash
tail -f logs/monitoring.log
```

## 性能优化

### 并发控制
- 默认最大并发任务数：5
- 可配置任务超时时间
- 智能任务队列管理

### 资源管理
- 浏览器实例复用
- 内存泄漏检测
- 自动清理无用资源

### 数据存储
- SQLite数据库（默认）
- 支持MySQL/PostgreSQL
- 数据压缩和归档
- 自动备份机制

## 扩展开发

### 添加新平台采集器
1. 在`src/data_collector.py`中创建新的采集器类
2. 继承`DataCollector`基类
3. 实现`collect`方法
4. 在`CollectorFactory`中注册新采集器

### 添加新通知渠道
1. 创建新的通知器类
2. 实现`send_notification`方法
3. 在配置系统中添加新渠道支持

### 自定义监控规则
1. 编辑`scheduler.py`中的时间窗口配置
2. 调整采集频率和策略
3. 配置自定义告警规则

## 许可证

MIT License

## 贡献指南

1. Fork本仓库
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 联系方式

- 项目主页：https://github.com/yourusername/group-buying-data-monitor
- 问题反馈：https://github.com/yourusername/group-buying-data-monitor/issues
- 文档：https://github.com/yourusername/group-buying-data-monitor/wiki

## 部署指南

详细部署说明请参考 [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)，包括：
- OpenClaw技能集成部署
- 独立运行部署
- Docker容器化部署
- 配置说明和故障排除

---

**版本**: 1.0.0  
**最后更新**: 2026-03-11  
**状态**: 生产就绪  
**维护者**: Your Team