# 热点跟踪与A股操作思路功能说明

## 功能概述

新增的热点跟踪功能能够：

1. **全球信源监控**：从Twitter、Google Trends、Bloomberg、Reuters、Investing.com、Yahoo Finance、Wall Street Journal、CNBC等全球信源抓取热点信息
2. **中文信源监控**：从新浪微博、雪球、金十数据、东方财富、财联社、华尔街见闻、智通财经、第一财经、抖音、微信、今日头条等中文信源抓取热点信息
3. **A股操作思路**：基于热点信息和当前A股行情，提供明日操作思路
4. **综合分析**：从基本面、财务比率、商业模式、管理实力、竞争优势和长期潜力角度进行分析

## 新增功能使用方法

### 1. 命令行使用

```bash
# 执行热点跟踪分析
python main_updated.py --hotspot-analysis

# 生成A股操作思路
python main_updated.py --a-share-ideas
```

### 2. Web API 使用

启动Web服务后，可通过以下API端点访问：

```bash
# 获取热点分析报告
curl http://localhost:8000/api/hotspot-analysis

# 获取全球热点信息
curl http://localhost:8000/api/global-hotspots

# 获取A股操作思路
curl http://localhost:8000/api/a-share-ideas
```

### 3. Web 页面访问

启动Web服务后，访问以下页面：

- `http://localhost:8000/hotspot-analysis` - 热点跟踪分析页面（注意：此页面会触发完整的热点分析，可能耗时较长）

## 新增API端点

| 端点 | 方法 | 描述 |
|------|------|------|
| `/api/hotspot-analysis` | GET | 热点跟踪综合分析 |
| `/api/global-hotspots` | GET | 全球热点信息 |
| `/api/a-share-ideas` | GET | A股操作思路 |
| `/hotspot-analysis` | GET | 热点跟踪分析页面 |

## 数据源说明

### 全球信源
- Twitter: 社交媒体热门话题
- Google Trends: 搜索趋势热点
- Bloomberg: 商业新闻
- Reuters: 路透社新闻
- Investing.com: 投资新闻
- Yahoo Finance: 财经新闻
- Wall Street Journal: 华尔街日报
- CNBC: 商业新闻频道

### 中文信源
- 新浪微博: 社交媒体热点
- 雪球: 投资社区
- 金十数据: 财经资讯
- 东方财富: 财经资讯
- 财联社: 财经资讯
- 华尔街见闻: 财经资讯
- 智通财经: 港股资讯
- 第一财经: 财经资讯
- 抖音: 短视频热点
- 微信: 社交平台热点
- 今日头条: 新闻资讯

## 分析维度

热点分析从以下维度进行：

1. **基本面分析**：公司基本面情况
2. **财务比率**：财务健康状况
3. **商业模式**：业务模式评估
4. **管理实力**：管理层能力
5. **竞争优势**：护城河分析
6. **长期潜力**：发展前景评估

## 风险提示

- 热点分析结果仅供参考，不构成投资建议
- 市场瞬息万变，分析结果可能快速过时
- 请结合自身风险承受能力做出投资决策
- 本功能依赖多个外部数据源，部分数据可能为模拟数据

## 配置要求

为了获得最佳分析效果，建议配置以下API密钥：

- Gemini API Key（用于AI分析）
- Tavily API Key（用于新闻搜索）
- SerpAPI Key（用于新闻搜索）

## 技术架构

- 热点跟踪引擎：`hotspot_tracker.py`
- API处理器：`web/hotspot_handlers.py`
- 模板渲染：`web/templates.py`中新增热点分析页面渲染
- 路由配置：`web/router.py`中新增相关路由

## 性能说明

热点分析功能会并发请求多个数据源，可能需要一定时间完成。建议：

- 在非高峰时段运行
- 避免频繁调用API端点
- 确保网络连接稳定