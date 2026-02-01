#!/bin/bash
# WebUI 控制脚本

cd ~/\.openclaw/workspace/daily_stock_analysis

case "${1:-status}" in
    "start")
        echo "🚀 启动 WebUI..."
        source venv/bin/activate
        WEBUI_PORT=8080 python webui.py > /tmp/webui.log 2>&1 &
        echo $! > /tmp/webui.pid
        echo "WebUI 已启动，PID: $(cat /tmp/webui.pid)"
        echo "访问地址: http://127.0.0.1:8080"
        ;;
    "stop")
        echo "🛑 停止 WebUI..."
        if [ -f /tmp/webui.pid ]; then
            PID=$(cat /tmp/webui.pid)
            kill $PID 2>/dev/null
            rm /tmp/webui.pid
            echo "WebUI 已停止"
        else
            pkill -f webui.py
            echo "WebUI 已停止"
        fi
        ;;
    "restart")
        echo "🔄 重启 WebUI..."
        $0 stop
        sleep 2
        $0 start
        ;;
    "status")
        if [ -f /tmp/webui.pid ]; then
            PID=$(cat /tmp/webui.pid)
            if ps -p $PID > /dev/null; then
                echo "✅ WebUI 正在运行 (PID: $PID)"
                echo "访问地址: http://127.0.0.1:8080"
            else
                echo "❌ WebUI 进程不存在 (PID: $PID)"
                rm /tmp/webui.pid
            fi
        else
            if pgrep -f "webui.py" > /dev/null; then
                echo "✅ WebUI 正在运行"
                echo "访问地址: http://127.0.0.1:8080"
            else
                echo "🔴 WebUI 未运行"
                echo "使用 '$0 start' 启动 WebUI"
            fi
        fi
        ;;
    "log")
        echo "📋 WebUI 日志:"
        tail -20 /tmp/webui.log 2>/dev/null || echo "无日志文件"
        ;;
    *)
        echo "📖 WebUI 控制脚本"
        echo ""
        echo "用法: $0 [command]"
        echo ""
        echo "命令:"
        echo "  start   - 启动 WebUI"
        echo "  stop    - 停止 WebUI"
        echo "  restart - 重启 WebUI"
        echo "  status  - 查看状态"
        echo "  log     - 查看日志"
        echo ""
        echo "当前状态:"
        $0 status
        ;;
esac