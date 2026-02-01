#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
千问API配置测试脚本
用于验证千问API配置是否正确
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_qwen_config():
    """测试千问配置"""
    print("🔍 测试千问API配置...")
    
    # 导入配置
    from src.config import get_config
    config = get_config()
    
    print(f"✅ Qwen API Key 存在: {'是' if config.qwen_api_key else '否'}")
    print(f"✅ Qwen Base URL: {config.qwen_base_url}")
    print(f"✅ Qwen Model: {config.qwen_model}")
    print(f"✅ Qwen Temperature: {config.qwen_temperature}")
    
    # 检查API Key是否有效
    if config.qwen_api_key and not config.qwen_api_key.startswith('your_') and len(config.qwen_api_key) > 10:
        print("✅ Qwen API Key 格式有效")
    else:
        print("❌ Qwen API Key 未配置或格式无效")
        print("   请在 .env 文件中设置 QWEN_API_KEY")
        return False
    
    # 测试AI适配器
    try:
        from src.ai_adapter import QwenAnalyzer
        print("\n🧪 初始化千问分析器...")
        qwen_analyzer = QwenAnalyzer()
        
        if qwen_analyzer.is_available():
            print("✅ 千问分析器初始化成功")
        else:
            print("❌ 千问分析器初始化失败")
            return False
            
    except Exception as e:
        print(f"❌ 初始化千问分析器时出错: {e}")
        return False
    
    # 测试AI适配器
    try:
        from src.ai_adapter import AIAdapter
        print("\n🧪 测试AI适配器...")
        adapter = AIAdapter()
        
        available_models = adapter.get_available_models()
        print(f"✅ 可用模型: {available_models}")
        
        if 'Qwen' in available_models:
            print("✅ 千问模型可用")
        else:
            print("❌ 千问模型不可用")
            return False
            
    except Exception as e:
        print(f"❌ 测试AI适配器时出错: {e}")
        return False
    
    print("\n🎉 千问API配置测试通过！")
    print("💡 提示：现在您可以运行主程序进行股票分析，系统将优先使用千问模型。")
    
    return True

def test_sample_analysis():
    """测试样本分析"""
    print("\n🧪 测试样本分析...")
    
    try:
        from src.ai_adapter import get_ai_analyzer
        
        # 创建一个简单的测试上下文
        test_context = {
            'code': '600519',  # 贵州茅台
            'date': '2026-02-01',
            'today': {
                'open': 1800.0,
                'high': 1850.0,
                'low': 1780.0,
                'close': 1820.0,
                'volume': 10000000,
                'amount': 18200000000,
                'pct_chg': 1.5,
                'ma5': 1810.0,
                'ma10': 1800.0,
                'ma20': 1790.0,
            },
            'ma_status': '多头排列 📈',
            'realtime': {
                'price': 1820.0,
                'volume_ratio': 1.2,
                'turnover_rate': 0.8,
                'pe_ratio': 25.5,
                'pb_ratio': 6.2,
            },
            'trend_analysis': {
                'trend_status': '多头趋势',
                'ma_alignment': 'MA5 > MA10 > MA20',
                'bias_ma5': 0.55,
                'volume_status': '正常',
                'buy_signal': '多头排列 + 低乖离率',
                'signal_score': 75,
            }
        }
        
        analyzer = get_ai_analyzer()
        
        if analyzer.is_available():
            print("✅ AI分析器可用，准备进行测试分析...")
            print("💡 注意：这将消耗少量API配额，请确认后再继续")
            
            response = input("是否继续测试分析？(y/N): ")
            if response.lower() != 'y':
                print("已取消测试分析")
                return True
                
            print("🚀 正在进行测试分析...")
            result = analyzer.analyze(test_context)
            
            print(f"✅ 分析完成!")
            print(f"股票: {result.name}({result.code})")
            print(f"操作建议: {result.operation_advice}")
            print(f"趋势预测: {result.trend_prediction}")
            print(f"综合评分: {result.sentiment_score}")
            print(f"分析摘要: {result.analysis_summary[:100]}...")
            
            return True
        else:
            print("⚠️ AI分析器不可用，无法进行测试分析")
            available_models = analyzer.get_available_models()
            print(f"可用模型: {available_models}")
            return False
            
    except Exception as e:
        print(f"❌ 测试样本分析时出错: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🎯 A股自选股智能分析系统 - 千问API配置测试")
    print("=" * 50)
    
    success = test_qwen_config()
    
    if success:
        test_sample_analysis()
    
    print("\n" + "=" * 50)
    print("测试完成")