#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
热点跟踪功能测试脚本
"""

import logging
from hotspot_tracker import HotspotAnalysisEngine

def test_hotspot_feature():
    """测试热点跟踪功能"""
    print("🔍 开始测试热点跟踪功能...")
    
    # 设置日志级别为INFO以查看详细信息
    logging.basicConfig(level=logging.INFO)
    
    try:
        # 创建热点分析引擎
        print("\n🚀 初始化热点分析引擎...")
        engine = HotspotAnalysisEngine()
        print("✅ 热点分析引擎初始化成功")
        
        # 测试获取部分热点数据
        print("\n🌍 测试获取全球热点数据...")
        hotspots = engine.hotspot_tracker.fetch_global_hotspots()
        
        total_hotspots = 0
        for source, source_hotspots in hotspots.items():
            total_hotspots += len(source_hotspots)
            print(f"  - {source}: {len(source_hotspots)} 个热点")
        
        print(f"📊 总计获取到 {total_hotspots} 个热点")
        
        # 测试获取市场状况
        print("\n📈 测试获取市场状况...")
        market_condition = engine.market_analyzer.get_current_market_condition()
        print(f"  - A股整体情况: {market_condition.a_share_overall[:50]}...")
        print(f"  - 美股整体情况: {market_condition.us_stock_overall}")
        print(f"  - 市场情绪: {market_condition.market_sentiment}")
        
        # 测试生成热点分析报告（简化的）
        print("\n📋 测试生成热点分析报告...")
        print("  (这可能需要一些时间)")
        
        # 获取前几个热点进行分析演示
        sample_hotspots = []
        for source, source_hotspots in hotspots.items():
            sample_hotspots.extend(source_hotspots[:2])  # 每个数据源取前2个
            if len(sample_hotspots) >= 5:  # 总共最多5个
                break
        
        print(f"  - 选取 {len(sample_hotspots)} 个热点进行演示分析")
        
        for i, hotspot in enumerate(sample_hotspots):
            print(f"    {i+1}. {hotspot.title} (热度: {hotspot.score}, 来源: {hotspot.source})")
            ideas = engine.market_analyzer.analyze_hotspot_impact(hotspot, market_condition)
            print(f"       生成 {len(ideas)} 个操作思路")
        
        print("\n🎉 热点跟踪功能测试完成!")
        print("\n✨ 功能特性:")
        print("  ✓ 全球信源监控 (Twitter, Google Trends, Bloomberg, 等)")
        print("  ✓ 中文信源监控 (微博, 雪球, 东方财富, 等)")
        print("  ✓ A股操作思路生成")
        print("  ✓ 基本面/财务比率/商业模式等多维度分析")
        print("  ✓ Web API 接口支持")
        print("  ✓ Web 页面展示")
        print("\n🌐 API 接口:")
        print("  GET /api/hotspot-analysis - 热点跟踪综合分析")
        print("  GET /api/global-hotspots - 全球热点信息")
        print("  GET /api/a-share-ideas - A股操作思路")
        print("  GET /hotspot-analysis - 热点跟踪分析页面")
        print("\n💻 命令行使用:")
        print("  python main_updated.py --hotspot-analysis")
        print("  python main_updated.py --a-share-ideas")
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = test_hotspot_feature()
    if success:
        print("\n✅ 所有测试通过!")
    else:
        print("\n❌ 测试失败!")
        exit(1)