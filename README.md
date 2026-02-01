# 股票智能分析系统

基于 [daily_stock_analysis](https://github.com/ZhuLinsen/daily_stock_analysis) 项目的本地部署版本。

## 🚀 部署状态

- **项目克隆**: ✓ 已完成 (2026-01-31)
- **虚拟环境**: ✓ 已创建
- **依赖安装**: ⏳ 进行中 (后台安装)
- **配置文件**: ✓ 已配置
- **AI 模型**: ✓ 已对接 Qwen (通过 OpenClaw)
- **通知渠道**: ✓ 已配置 Telegram

## 📋 配置详情

- **股票列表**: 600519,000858,300750
- **AI 模型**: Qwen Coder (通过 OpenClaw 配置)
- **通知方式**: Telegram (Bot Token 已配置)
- **代理设置**: HTTP/HTTPS 代理 (127.0.0.1:1087)

## 🚀 快速启动

```bash
# 检查安装状态
./check_install.sh

# 启动系统（交互式菜单）
./start.sh

# 直接运行分析
./start.sh run

# 启动 WebUI
./start.sh webui
```

## ⚙️ 配置文件

- 主配置: `.env`
- 依赖: `requirements.txt`
- 主程序: `main.py`

## 📊 功能特性

- AI 驱动的股票分析
- 多维度技术指标分析
- 实时行情获取
- 自动推送报告到 Telegram
- 支持 A股/港股/美股

## 🔄 更新日志

**2026-01-31**
- 完成项目克隆和基础环境搭建
- 配置 Qwen AI 模型对接
- 配置 Telegram 通知渠道
- 设置代理以支持网络访问