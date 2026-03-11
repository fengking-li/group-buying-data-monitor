# 团购监测系统 - OpenClaw技能部署指南

本文档详细说明如何将团购监测系统部署为OpenClaw技能，以及如何配置和使用该系统。

## 目录

1. [部署选项](#部署选项)
2. [作为OpenClaw技能部署](#作为openclaw技能部署)
3. [独立运行部署](#独立运行部署)
4. [配置说明](#配置说明)
5. [监控和告警](#监控和告警)
6. [故障排除](#故障排除)

## 部署选项

### 选项1：作为OpenClaw技能（推荐）
- 集成到现有OpenClaw实例中
- 通过OpenClaw命令触发监控任务
- 使用OpenClaw的调度器和通知系统
- 支持多节点部署

### 选项2：独立运行
- 作为独立的Python应用运行
- 使用内置调度器和通知系统
- 支持Docker容器化部署
- 适合专用监控服务器

### 选项3：混合部署
- 核心数据采集作为OpenClaw技能
- 前端展示和告警独立运行
- 数据存储共享

## 作为OpenClaw技能部署

### 步骤1：准备技能文件

1. **复制技能目录**：
   ```bash
   # 假设OpenClaw安装在 /usr/lib/node_modules/openclaw
   cp -r /root/.openclaw/workspace/openclaw_group_buying_monitor \
         /usr/lib/node_modules/openclaw/skills/group-buying-data-monitor
   ```

2. **验证技能结构**：
   ```bash
   ls -la /usr/lib/node_modules/openclaw/skills/group-buying-data-monitor/
   # 应该包含：SKILL.md, src/, config/, main.py 等文件
   ```

### 步骤2：配置OpenClaw

1. **修改OpenClaw配置文件**：
   ```bash
   sudo nano /root/.openclaw/openclaw.json
   ```

2. **添加技能配置**：
   ```json
   {
     "skills": {
       "group-buying-data-monitor": {
         "enabled": true,
         "configPath": "/root/.openclaw/workspace/openclaw_group_buying_monitor/config/config.json",
         "notification": {
           "feishu": {
             "webhook": "YOUR_FEISHU_WEBHOOK_URL"
           },
           "whatsapp": {
             "enabled": true,
             "to": "+6587476577"
           }
         },
         "monitoring": {
           "intervalMinutes": 30,
           "maxConcurrentTasks": 5,
           "timeoutSeconds": 30
         }
       }
     }
   }
   ```

### 步骤3：环境变量配置

1. **创建环境文件**：
   ```bash
   cp /root/.openclaw/workspace/openclaw_group_buying_monitor/.env.example \
      /root/.openclaw/workspace/openclaw_group_buying_monitor/.env
   ```

2. **编辑环境变量**：
   ```bash
   nano /root/.openclaw/workspace/openclaw_group_buying_monitor/.env
   ```
   
   必须配置的变量：
   ```bash
   # GitHub API Token
   GITHUB_TOKEN=ghp_your_token_here
   
   # 飞书机器人Webhook
   FEISHU_WEBHOOK_URL=https://open.feishu.cn/open-apis/bot/v2/hook/your_token
   
   # 各平台登录凭证（可选）
   DIANPING_USERNAME=your_username
   DIANPING_PASSWORD=your_password
   DOUYIN_USERNAME=your_username
   DOUYIN_PASSWORD=your_password
   ```

### 步骤4：重启OpenClaw

```bash
sudo systemctl restart openclaw
# 或
openclaw gateway restart
```

### 步骤5：验证部署

1. **检查技能是否加载**：
   ```bash
   openclaw skill list | grep group-buying
   ```

2. **测试技能命令**：
   ```bash
   openclaw skill group-buying-data-monitor help
   ```

3. **运行演示**：
   ```bash
   openclaw skill group-buying-data-monitor demo
   ```

## 技能命令参考

### 基本命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `monitor` | 启动监控任务 | `openclaw skill group-buying-data-monitor monitor --platform dianping` |
| `schedule` | 管理定时任务 | `openclaw skill group-buying-data-monitor schedule add --time "10:00"` |
| `query` | 查询历史数据 | `openclaw skill group-buying-data-monitor query --platform meituan --days 7` |
| `status` | 查看系统状态 | `openclaw skill group-buying-data-monitor status` |
| `demo` | 运行演示 | `openclaw skill group-buying-data-monitor demo` |
| `config` | 查看/修改配置 | `openclaw skill group-buying-data-monitor config show` |

### 监控命令示例

1. **监控特定平台**：
   ```bash
   openclaw skill group-buying-data-monitor monitor \
     --platform dianping \
     --shop-id 12345678 \
     --interval 30
   ```

2. **监控多个平台**：
   ```bash
   openclaw skill group-buying-data-monitor monitor \
     --platforms dianping,meituan,eleme \
     --shops shops.json \
     --notify feishu
   ```

3. **定时监控任务**：
   ```bash
   openclaw skill group-buying-data-monitor schedule add \
     --name "午餐时间监控" \
     --time "10:30-12:30" \
     --platforms meituan,eleme \
     --days 1,2,3,4,5
   ```

## 独立运行部署

### Docker部署（推荐）

1. **构建Docker镜像**：
   ```bash
   cd /root/.openclaw/workspace/openclaw_group_buying_monitor
   docker build -t group-buying-monitor:latest .
   ```

2. **运行容器**：
   ```bash
   docker run -d \
     --name group-buying-monitor \
     -v $(pwd)/config:/app/config \
     -v $(pwd)/data:/app/data \
     -v $(pwd)/logs:/app/logs \
     --env-file .env \
     group-buying-monitor:latest
   ```

3. **查看日志**：
   ```bash
   docker logs -f group-buying-monitor
   ```

### 直接运行

1. **安装依赖**：
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. **运行系统**：
   ```bash
   python main.py
   ```

3. **带参数运行**：
   ```bash
   python main.py \
     --config config/config.json \
     --interval 30 \
     --platforms dianping,meituan \
     --notify feishu,whatsapp
   ```

## 配置说明

### 配置文件结构

```json
{
  "shops": [
    {
      "shop_id": "dp_001",
      "name": "测试门店",
      "platform": "dianping",
      "url": "https://www.dianping.com/shop/12345678",
      "credentials": {
        "username": "user@example.com",
        "password": "your_password"
      },
      "monitoring": {
        "enabled": true,
        "interval_minutes": 60,
        "metrics": ["rating", "review_count", "avg_price"]
      }
    }
  ],
  "platforms": {
    "dianping": {
      "enabled": true,
      "request_interval": 10,
      "max_retries": 3,
      "requires_login": true
    },
    "meituan": {
      "enabled": true,
      "request_interval": 5,
      "max_retries": 3,
      "requires_login": false
    }
  },
  "notification": {
    "feishu": {
      "enabled": true,
      "webhook": "YOUR_WEBHOOK_URL",
      "thresholds": {
        "rating_change": 0.5,
        "sales_drop": 0.3
      }
    },
    "whatsapp": {
      "enabled": true,
      "to": "+6587476577",
      "urgent_only": true
    }
  },
  "monitoring": {
    "check_interval_minutes": 30,
    "concurrent_tasks": 5,
    "timeout_seconds": 30,
    "data_retention_days": 90
  }
}
```

### 重要配置项

1. **平台凭证**：大众点评和抖音需要登录凭证
2. **监控间隔**：建议30-60分钟，避免触发反爬机制
3. **通知阈值**：设置合理的告警阈值，避免频繁告警
4. **数据保留**：根据存储容量设置数据保留时间

## 监控和告警

### 监控指标

1. **系统健康**：
   - 采集任务成功率
   - 响应时间
   - 错误率
   - 数据新鲜度

2. **业务指标**：
   - 评分变化趋势
   - 销量波动
   - 评论增长
   - 竞品对比

### 告警规则

1. **紧急告警**（立即通知）：
   - 采集任务连续失败3次
   - 平台登录失效
   - 数据存储空间不足80%

2. **重要告警**（每小时汇总）：
   - 评分下降超过0.5分
   - 销量下跌超过30%
   - 新出现负面评论

3. **信息通知**（每日汇总）：
   - 正常数据采集结果
   - 系统运行状态
   - 竞品分析报告

### 通知渠道

1. **飞书机器人**：实时告警和日常报告
2. **WhatsApp**：紧急告警和重要更新
3. **电子邮件**：日报和周报
4. **数据库**：历史数据查询和分析

## 故障排除

### 常见问题

#### 问题1：Playwright启动失败
**症状**：`playwright._impl._api_types.Error: Failed to launch browser`
**解决方案**：
```bash
# 重新安装Playwright
playwright install chromium
# 或指定chromium路径
export PLAYWRIGHT_CHROMIUM_PATH=/usr/bin/chromium
```

#### 问题2：平台登录失败
**症状**：`登录验证失败` 或 `需要验证码`
**解决方案**：
1. 检查用户名密码是否正确
2. 平台可能有验证码，需要手动登录一次
3. 考虑使用Cookie方式登录

#### 问题3：数据采集失败
**症状**：`页面元素未找到` 或 `反爬虫检测`
**解决方案**：
1. 增加请求间隔时间
2. 使用代理IP
3. 更新页面选择器
4. 启用JavaScript渲染

#### 问题4：通知发送失败
**症状**：`Webhook请求失败` 或 `权限不足`
**解决方案**：
1. 检查Webhook URL是否正确
2. 验证API Token权限
3. 检查网络连接

### 调试模式

启用调试日志：
```bash
python main.py --debug --log-level DEBUG
```

### 性能优化

1. **并发控制**：根据服务器性能调整并发任务数
2. **缓存策略**：启用数据缓存减少重复采集
3. **连接池**：复用HTTP连接提高效率
4. **批量处理**：合并相似任务减少请求次数

## 维护指南

### 日常维护

1. **日志检查**：每日检查错误日志
2. **数据备份**：定期备份监控数据
3. **配置更新**：及时更新平台选择器
4. **依赖更新**：定期更新Python包

### 监控维护

1. **性能监控**：监控系统资源使用情况
2. **数据质量**：定期验证采集数据准确性
3. **告警测试**：定期测试告警功能
4. **安全更新**：及时应用安全补丁

### 扩展开发

1. **新平台支持**：参考现有采集器实现新平台
2. **新功能开发**：基于现有架构添加新功能
3. **性能优化**：根据实际使用情况优化性能
4. **集成扩展**：集成到更多系统和服务

## 支持与联系

如有问题或建议，请联系：

- **GitHub Issues**: [https://github.com/zzjpython/group-buying-data-monitor/issues](https://github.com/zzjpython/group-buying-data-monitor/issues)
- **项目文档**: [SKILL.md](SKILL.md) 和 [README.md](README.md)

---

**版本**: 1.0.0  
**更新日期**: 2026-03-11  
**兼容性**: OpenClaw 1.0+, Python 3.8+  
**许可证**: MIT