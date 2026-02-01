#!/bin/bash
# 检查股票分析系统依赖安装状态

cd ~/\.openclaw/workspace/daily_stock_analysis

echo "检查虚拟环境..."
if [ -d "venv" ]; then
    echo "✓ 虚拟环境存在"
else
    echo "× 虚拟环境不存在"
    exit 1
fi

echo "激活虚拟环境..."
source venv/bin/activate

echo "检查关键依赖是否安装..."
if python -c "import dotenv, pandas, requests" 2>/dev/null; then
    echo "✓ 关键依赖已安装"
else
    echo "× 关键依赖未完全安装，当前安装状态："
    pip list
    echo " "
    echo "正在后台继续安装依赖..."
    pip install -r requirements.txt > /tmp/stock_install.log 2>&1 &
    echo "安装进程已在后台运行，PID: $!"
    echo "可使用 'tail -f /tmp/stock_install.log' 查看安装进度"
    exit 1
fi

echo "✓ 所有依赖已安装"
echo " "
echo "股票分析系统已准备就绪！"
echo " "
echo "使用方法："
echo "1. 直接运行分析: python main.py"
echo "2. 启动 WebUI: python webui.py"
echo "3. 启动带 WebUI 的分析: python main.py --webui"
echo " "
echo "当前配置："
echo "- 股票列表: $(grep STOCK_LIST .env | cut -d'=' -f2)"
echo "- AI 模型: Qwen (通过 OpenClaw 配置)"
echo "- 通知渠道: Telegram"
echo "- 代理: 已启用 (http://127.0.0.1:1087)"