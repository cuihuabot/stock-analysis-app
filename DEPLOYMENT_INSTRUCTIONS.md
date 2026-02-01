# 部署说明

## 如何将更新推送到GitHub

由于权限限制，您需要手动将更新推送到GitHub。请按照以下步骤操作：

### 1. 配置Git凭据
```bash
# 设置您的GitHub用户名和邮箱
git config --global user.name "your-github-username"
git config --global user.email "your-email@example.com"

# 配置GitHub访问令牌（推荐）
git config --global credential.helper store
```

### 2. 验证远程仓库
```bash
cd /Users/sendoh/.openclaw/workspace/stock-analysis-app
git remote -v
```

### 3. 推送更改
```bash
# 推送到GitHub
git push -u origin main
```

## 如果需要重新设置仓库

如果您需要重新设置远程仓库，请执行以下命令：

```bash
cd /Users/sendoh/.openclaw/workspace/stock-analysis-app

# 移除现有远程（如有）
git remote remove origin

# 添加新的远程仓库URL（替换为您自己的仓库URL）
git remote add origin https://github.com/YOUR_USERNAME/stock-analysis-app.git

# 推送更改
git push -u origin main
```

## 功能概述

新添加的热点跟踪功能包括：

### 新增文件
- `hotspot_tracker.py` - 热点跟踪核心模块
- `web/hotspot_handlers.py` - Web API处理器
- `HOTSPOT_FEATURE_README.md` - 使用说明
- `FINAL_IMPLEMENTATION_SUMMARY.md` - 实现总结
- `test_hotspot_feature.py` - 功能测试脚本

### 功能特点
1. **全球信源监控** - 从20+全球和中文信源抓取热点
2. **智能排序** - 按热度评分对热点进行排序
3. **A股操作思路** - 基于热点信息提供操作建议
4. **多维分析** - 从基本面、财务比率等多维度分析
5. **Web API** - 提供RESTful API接口
6. **可视化页面** - 美观的Web界面展示

### API端点
- `GET /api/hotspot-analysis` - 热点跟踪综合分析
- `GET /api/global-hotspots` - 全球热点信息
- `GET /api/a-share-ideas` - A股操作思路
- `GET /hotspot-analysis` - 热点跟踪分析页面

### 命令行支持
- `python main_updated.py --hotspot-analysis` - 执行热点跟踪分析
- `python main_updated.py --a-share-ideas` - 生成A股操作思路

## 依赖项

确保安装了所需的依赖项：
```bash
pip install -r requirements.txt
```

## 配置要求

为了获得最佳分析效果，建议配置以下API密钥：
- Gemini API Key（用于AI分析）
- Tavily API Key（用于新闻搜索）
- SerpAPI Key（用于新闻搜索）