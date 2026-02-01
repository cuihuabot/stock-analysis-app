# -*- coding: utf-8 -*-
"""
===================================
热点跟踪API处理器
===================================

职责：
1. 处理热点跟踪相关的API请求
2. 调用热点分析引擎
3. 返回格式化的热点分析结果
"""

import json
import logging
from http import HTTPStatus
from datetime import datetime
from typing import Dict, Any, TYPE_CHECKING

from web.handlers import JsonResponse
from hotspot_tracker import HotspotAnalysisEngine

if TYPE_CHECKING:
    from http.server import BaseHTTPRequestHandler

logger = logging.getLogger(__name__)


class HotspotApiHandler:
    """热点跟踪API处理器"""
    
    def __init__(self):
        self.engine = HotspotAnalysisEngine()
    
    def handle_hotspot_analysis(self, query: Dict[str, list]) -> JsonResponse:
        """
        获取热点分析 GET /api/hotspot-analysis
        
        Args:
            query: URL 查询参数
            
        Returns:
            热点分析结果
        """
        try:
            logger.info("开始执行热点分析...")
            
            # 生成热点分析报告
            report = self.engine.generate_hotspot_analysis_report()
            
            response_data = {
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "data": report
            }
            
            logger.info("热点分析完成")
            return JsonResponse(response_data)
            
        except Exception as e:
            logger.error(f"热点分析失败: {e}")
            return JsonResponse(
                {
                    "success": False,
                    "error": f"热点分析失败: {str(e)}",
                    "timestamp": datetime.now().isoformat()
                },
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )
    
    def handle_global_hotspots(self, query: Dict[str, list]) -> JsonResponse:
        """
        获取全球热点 GET /api/global-hotspots
        
        Args:
            query: URL 查询参数
            
        Returns:
            全球热点信息
        """
        try:
            logger.info("开始获取全球热点...")
            
            # 获取热点跟踪器实例
            hotspots = self.engine.hotspot_tracker.fetch_global_hotspots()
            
            # 按热度分数排序并限制数量
            flattened_hotspots = []
            for source, source_hotspots in hotspots.items():
                for hotspot in source_hotspots[:5]:  # 每个数据源取前5个
                    flattened_hotspots.append({
                        'title': hotspot.title,
                        'source': hotspot.source,
                        'category': hotspot.category,
                        'score': hotspot.score,
                        'timestamp': hotspot.timestamp,
                        'url': hotspot.url,
                        'summary': hotspot.summary,
                        'related_stocks': hotspot.related_stocks[:5]  # 限制相关股票数量
                    })
            
            # 按热度分数全局排序
            flattened_hotspots.sort(key=lambda x: x['score'], reverse=True)
            
            response_data = {
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "total_count": len(flattened_hotspots),
                "data": flattened_hotspots
            }
            
            logger.info(f"获取到 {len(flattened_hotspots)} 个全球热点")
            return JsonResponse(response_data)
            
        except Exception as e:
            logger.error(f"获取全球热点失败: {e}")
            return JsonResponse(
                {
                    "success": False,
                    "error": f"获取全球热点失败: {str(e)}",
                    "timestamp": datetime.now().isoformat()
                },
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )
    
    def handle_a_share_ideas(self, query: Dict[str, list]) -> JsonResponse:
        """
        获取A股操作思路 GET /api/a-share-ideas
        
        Args:
            query: URL 查询参数
            
        Returns:
            A股操作思路
        """
        try:
            logger.info("开始生成A股操作思路...")
            
            # 生成热点分析报告以获取A股操作思路
            report = self.engine.generate_hotspot_analysis_report()
            
            a_share_ideas = report.get('a_share_operation_ideas', [])
            
            response_data = {
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "total_ideas": len(a_share_ideas),
                "data": a_share_ideas
            }
            
            logger.info(f"生成了 {len(a_share_ideas)} 个A股操作思路")
            return JsonResponse(response_data)
            
        except Exception as e:
            logger.error(f"生成A股操作思路失败: {e}")
            return JsonResponse(
                {
                    "success": False,
                    "error": f"生成A股操作思路失败: {str(e)}",
                    "timestamp": datetime.now().isoformat()
                },
                status=HTTPStatus.INTERNAL_SERVER_ERROR
            )


# 全局处理器实例
_hotspot_api_handler: HotspotApiHandler | None = None


def get_hotspot_api_handler() -> HotspotApiHandler:
    """获取热点API处理器实例"""
    global _hotspot_api_handler
    if _hotspot_api_handler is None:
        _hotspot_api_handler = HotspotApiHandler()
    return _hotspot_api_handler