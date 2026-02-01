#!/bin/bash
# 监控股票分析系统依赖安装进度

echo "🔍 监控股票智能分析系统依赖安装进度..."

while true; do
    if [ -f /tmp/stock_install.log ]; then
        echo " "
        echo "📊 安装进度 (最后 10 行日志):"
        tail -10 /tmp/stock_install.log
        
        if grep -q "Successfully installed" /tmp/stock_install.log; then
            echo " "
            echo "✅ 依赖安装完成！"
            
            cd ~/\.openclaw/workspace/daily_stock_analysis
            source venv/bin/activate
            
            # 检查关键依赖
            if python -c "import dotenv, pandas, requests" 2>/dev/null; then
                echo "✅ 所有关键依赖验证通过"
                
                echo " "
                echo "🎉 股票智能分析系统部署完成！"
                echo " "
                echo "📋 部署总结:"
                echo "   - 项目位置: ~/\.openclaw/workspace/daily_stock_analysis"
                echo "   - 虚拟环境: 已创建并激活"
                echo "   - AI模型: 已配置 Qwen (通过 OpenClaw)"
                echo "   - 通知渠道: 已配置 Telegram"
                echo "   - 代理设置: 已启用 (127.0.0.1:1087)"
                echo " "
                echo "🚀 快速启动命令:"
                echo "   cd ~/\.openclaw/workspace/daily_stock_analysis"
                echo "   ./start.sh"
                echo " "
                echo "或使用快捷方式:"
                echo "   ~/\.openclaw/workspace/start_stock_analyzer.sh"
                echo " "
                break
            else
                echo "⚠️ 部分依赖仍未安装完成，继续监控..."
            fi
        fi
    else
        echo "⏳ 等待安装日志文件创建..."
    fi
    
    echo "⏳ 继续监控中... (按 Ctrl+C 退出监控)"
    sleep 10
done