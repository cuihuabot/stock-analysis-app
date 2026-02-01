#!/bin/bash
# 启动股票智能分析系统

cd ~/\.openclaw/workspace/daily_stock_analysis

echo "🔍 检查依赖安装状态..."

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "❌ 虚拟环境不存在，请先创建虚拟环境"
    exit 1
fi

# 激活虚拟环境
source venv/bin/activate

# 检查是否可以导入主要依赖
if python -c "import dotenv, requests, pandas" 2>/dev/null; then
    echo "✅ 依赖检查通过"
else
    echo "❌ 依赖未完全安装，请等待安装完成"
    echo "   安装日志: tail -f /tmp/stock_install.log"
    exit 1
fi

echo "🚀 启动股票智能分析系统"

# 显示当前配置
echo "📋 当前配置预览:"
echo "   - 股票列表: $(grep STOCK_LIST .env | cut -d'=' -f2)"
echo "   - 通知渠道: Telegram"
echo "   - 代理设置: $(echo $HTTP_PROXY)"

echo ""
echo "💡 可用命令:"
echo "   1. 运行单次分析: python main.py"
echo "   2. 启动 WebUI: python webui.py"
echo "   3. 启动带 WebUI 的分析: python main.py --webui"
echo ""

# 根据参数决定运行模式
case "${1:-menu}" in
    "run")
        echo "🏃‍♂️ 开始执行股票分析..."
        python main.py
        ;;
    "webui")
        echo "🌐 启动 WebUI 界面..."
        python webui.py
        ;;
    "test")
        echo "🧪 运行环境测试..."
        python test_env.py
        ;;
    *)
        echo "📋 请选择运行模式:"
        echo "   $0 run     - 执行股票分析"
        echo "   $0 webui   - 启动 WebUI"
        echo "   $0 test    - 测试环境"
        echo ""
        read -p "请输入选择 (run/webui/test): " choice
        case $choice in
            "run") 
                python main.py
                ;;
            "webui")
                python webui.py
                ;;
            "test")
                python test_env.py
                ;;
            *)
                echo "❌ 无效选择"
                ;;
        esac
        ;;
esac