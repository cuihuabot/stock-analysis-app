# -*- coding: utf-8 -*-
"""
===================================
Web 模板层 - HTML 页面渲染
===================================

职责：
1. 生成 HTML 页面
2. 提供页面模板
3. 格式化数据显示
"""

from __future__ import annotations

import html
from typing import List, Dict, Any, Optional
from datetime import datetime


def escape_html(text: str) -> str:
    """转义 HTML 特殊字符"""
    if text is None:
        return ""
    return html.escape(str(text))


def format_timestamp(timestamp: str) -> str:
    """格式化时间戳"""
    try:
        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return dt.strftime('%m-%d %H:%M')
    except:
        return timestamp


def render_config_page(stock_list: str, env_filename: str, message: str = "") -> bytes:
    """渲染配置页面"""
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>股票分析配置</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }}
        .form-group {{
            margin-bottom: 20px;
        }}
        label {{
            display: block;
            margin-bottom: 8px;
            font-weight: bold;
            color: #555;
        }}
        textarea {{
            width: 100%;
            height: 200px;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-family: monospace;
            font-size: 14px;
            resize: vertical;
        }}
        button {{
            background-color: #007bff;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 16px;
        }}
        button:hover {{
            background-color: #0056b3;
        }}
        .message {{
            padding: 10px;
            margin-bottom: 20px;
            border-radius: 4px;
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }}
        .env-info {{
            background-color: #f8f9fa;
            padding: 10px;
            border-radius: 4px;
            margin-bottom: 20px;
            font-size: 14px;
            color: #666;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>股票分析配置</h1>
        
        {f'<div class="message">{escape_html(message)}</div>' if message else ''}
        
        <div class="env-info">
            当前配置文件: <strong>{escape_html(env_filename)}</strong>
        </div>
        
        <form method="post" action="/update">
            <div class="form-group">
                <label for="stock_list">自选股列表 (每行一个股票代码):</label>
                <textarea id="stock_list" name="stock_list">{escape_html(stock_list)}</textarea>
            </div>
            <button type="submit">保存配置</button>
        </form>
        
        <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee;">
            <h3>使用说明</h3>
            <ul>
                <li>请输入股票代码，每行一个</li>
                <li>A股：6位数字代码 (如 600519)</li>
                <li>美股：字母代码 (如 AAPL)</li>
                <li>港股：5位数字代码 (如 00700)</li>
            </ul>
            
            <h3>API 接口</h3>
            <ul>
                <li><code>/analysis?code=600519</code> - 分析单只股票</li>
                <li><code>/tasks</code> - 查看任务列表</li>
                <li><code>/task?id=task_id</code> - 查看任务状态</li>
                <li><code>/health</code> - 健康检查</li>
                <li><code>/api/hotspot-analysis</code> - 热点跟踪综合分析</li>
                <li><code>/api/global-hotspots</code> - 全球热点信息</li>
                <li><code>/api/a-share-ideas</code> - A股操作思路</li>
            </ul>
        </div>
    </div>
</body>
</html>
"""
    return html_content.encode('utf-8')


def render_hotspot_analysis_page(report: Dict[str, Any]) -> bytes:
    """渲染热点分析结果页面"""
    # 格式化市场状况
    market_cond = report.get('market_condition', {})
    a_share_overall = market_cond.get('a_share_overall', '数据获取中...')
    us_stock_overall = market_cond.get('us_stock_overall', '数据获取中...')
    market_sentiment = market_cond.get('market_sentiment', '数据获取中...')
    
    # 格式化热点信息
    hotspots_html = ""
    hotspots = report.get('global_hotspots', [])[:10]  # 只显示前10个热点
    
    for hotspot in hotspots:
        title = escape_html(hotspot.get('title', ''))
        source = escape_html(hotspot.get('source', ''))
        category = escape_html(hotspot.get('category', ''))
        score = hotspot.get('score', 0)
        summary = escape_html(hotspot.get('summary', ''))
        timestamp = escape_html(hotspot.get('timestamp', ''))
        related_stocks = ', '.join(hotspot.get('related_stocks', [])[:3])  # 只显示前3个
        
        hotspots_html += f"""
        <div class="hotspot-item">
            <div class="hotspot-header">
                <span class="hotspot-title">{title}</span>
                <span class="hotspot-source">{source}</span>
                <span class="hotspot-category">{category}</span>
                <span class="hotspot-score">热度: {score}</span>
            </div>
            <div class="hotspot-summary">{summary}</div>
            <div class="hotspot-meta">
                <span class="hotspot-time">{format_timestamp(timestamp)}</span>
                <span class="hotspot-stocks">关联股票: {related_stocks}</span>
            </div>
        </div>
        """
    
    # 格式化A股操作思路
    a_share_ideas_html = ""
    a_share_ideas = report.get('a_share_operation_ideas', [])[:5]  # 只显示前5个
    
    for idea in a_share_ideas:
        stocks = ', '.join(idea.get('target_stocks', []))
        operation = escape_html(idea.get('operation_type', ''))
        reason = escape_html(idea.get('reason', ''))
        timing = escape_html(idea.get('timing', ''))
        risk_level = escape_html(idea.get('risk_assessment', ''))
        
        # 根据操作类型设置颜色
        op_color = {
            '买入': '#28a745',
            '加仓': '#20c997',
            '持有': '#ffc107',
            '观望': '#17a2b8',
            '减仓': '#fd7e14',
            '卖出': '#dc3545'
        }.get(operation, '#6c757d')
        
        a_share_ideas_html += f"""
        <div class="idea-item">
            <div class="idea-header">
                <span class="idea-operation" style="color: {op_color}; font-weight: bold;">{operation}</span>
                <span class="idea-stocks">{stocks}</span>
                <span class="idea-timing">{timing}</span>
            </div>
            <div class="idea-reason">{reason}</div>
            <div class="idea-risk">风险评估: {risk_level}</div>
        </div>
        """
    
    # 格式化AI综合分析
    ai_synthesis = escape_html(report.get('ai_synthesis', 'AI综合分析生成中...'))
    
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>热点跟踪分析报告</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
            line-height: 1.6;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            text-align: center;
            margin-bottom: 10px;
        }}
        .subtitle {{
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 16px;
        }}
        .section {{
            margin-bottom: 30px;
            padding: 20px;
            border: 1px solid #eee;
            border-radius: 6px;
            background-color: #fafafa;
        }}
        .section-title {{
            font-size: 18px;
            font-weight: bold;
            color: #495057;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #dee2e6;
        }}
        .market-overview {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        .market-card {{
            background: white;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #007bff;
        }}
        .hotspot-item {{
            background: white;
            margin-bottom: 15px;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #28a745;
        }}
        .hotspot-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
            flex-wrap: wrap;
        }}
        .hotspot-title {{
            font-weight: bold;
            color: #212529;
            font-size: 16px;
        }}
        .hotspot-source {{
            background: #e9ecef;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 12px;
            color: #6c757d;
        }}
        .hotspot-category {{
            background: #d1ecf1;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 12px;
            color: #0c5460;
        }}
        .hotspot-score {{
            background: #d4edda;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 12px;
            color: #155724;
            font-weight: bold;
        }}
        .hotspot-summary {{
            color: #495057;
            margin-bottom: 8px;
            font-size: 14px;
        }}
        .hotspot-meta {{
            display: flex;
            justify-content: space-between;
            font-size: 12px;
            color: #6c757d;
        }}
        .idea-item {{
            background: white;
            margin-bottom: 15px;
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid #ffc107;
        }}
        .idea-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;
            flex-wrap: wrap;
        }}
        .idea-operation {{
            font-weight: bold;
            font-size: 16px;
        }}
        .idea-stocks {{
            color: #495057;
            font-family: monospace;
        }}
        .idea-timing {{
            color: #6c757d;
            font-size: 12px;
        }}
        .idea-reason {{
            color: #495057;
            margin-bottom: 8px;
            font-style: italic;
        }}
        .idea-risk {{
            font-size: 12px;
            color: #dc3545;
        }}
        .ai-synthesis {{
            white-space: pre-wrap;
            background: #f8f9fa;
            padding: 15px;
            border-radius: 6px;
            font-size: 14px;
            line-height: 1.8;
        }}
        @media (max-width: 768px) {{
            .container {{
                padding: 15px;
            }}
            .hotspot-header, .idea-header {{
                flex-direction: column;
                align-items: flex-start;
                gap: 5px;
            }}
            .market-overview {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>热点跟踪分析报告</h1>
        <div class="subtitle">生成时间: {report.get('report_time', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}</div>
        
        <div class="section">
            <div class="section-title">📈 市场概况</div>
            <div class="market-overview">
                <div class="market-card">
                    <h4>A股整体情况</h4>
                    <p>{a_share_overall}</p>
                </div>
                <div class="market-card">
                    <h4>美股整体情况</h4>
                    <p>{us_stock_overall}</p>
                </div>
                <div class="market-card">
                    <h4>市场情绪</h4>
                    <p>{market_sentiment}</p>
                </div>
            </div>
        </div>
        
        <div class="section">
            <div class="section-title">🔥 全球热点追踪</div>
            {hotspots_html if hotspots_html else '<p>暂无热点信息</p>'}
        </div>
        
        <div class="section">
            <div class="section-title">💡 A股操作思路</div>
            {a_share_ideas_html if a_share_ideas_html else '<p>暂无A股操作思路</p>'}
        </div>
        
        <div class="section">
            <div class="section-title">🤖 AI综合分析</div>
            <div class="ai-synthesis">{ai_synthesis}</div>
        </div>
    </div>
</body>
</html>
"""
    return html_content.encode('utf-8')


def render_error_page(status_code: int, title: str, message: str) -> bytes:
    """渲染错误页面"""
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{status_code} - {title}</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
        }}
        .container {{
            max-width: 600px;
            background: white;
            border-radius: 8px;
            padding: 40px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .error-code {{
            font-size: 72px;
            color: #dc3545;
            margin-bottom: 20px;
            font-weight: bold;
        }}
        .error-title {{
            font-size: 24px;
            color: #dc3545;
            margin-bottom: 20px;
        }}
        .error-message {{
            color: #666;
            margin-bottom: 30px;
            line-height: 1.6;
        }}
        .back-link {{
            color: #007bff;
            text-decoration: none;
            font-weight: bold;
        }}
        .back-link:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="error-code">{status_code}</div>
        <div class="error-title">{title}</div>
        <div class="error-message">{escape_html(message)}</div>
        <a href="/" class="back-link">← 返回首页</a>
    </div>
</body>
</html>
"""
    return html_content.encode('utf-8')