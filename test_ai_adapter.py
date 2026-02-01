#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试AI适配器是否正确配置了千问API
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_ai_adapter():
    """测试AI适配器"""
    print("🔍 测试AI适配器配置...")
    
    # 导入配置
    from src.config import get_config
    config = get_config()
    
    print(f"✅ Qwen API Key 存在: {'是' if config.qwen_api_key else '否'}")
    print(f"✅ Qwen Base URL: {config.qwen_base_url}")
    print(f"✅ Qwen Model: {config.qwen_model}")
    
    # 检查API Key是否有效
    if config.qwen_api_key and not config.qwen_api_key.startswith('your_') and len(config.qwen_api_key) > 10:
        print("✅ Qwen API Key 格式有效")
    else:
        print("❌ Qwen API Key 未配置或格式无效")
        return False
    
    # 测试AI适配器
    try:
        from src.ai_adapter import AIAdapter
        print("\n🧪 初始化AI适配器...")
        adapter = AIAdapter()
        
        available_models = adapter.get_available_models()
        print(f"✅ 可用模型: {available_models}")
        
        print(f"✅ 首选分析器: {adapter.primary_name}")
        
        if adapter.is_available():
            print("✅ AI适配器可用")
        else:
            print("❌ AI适配器不可用")
            return False
            
    except Exception as e:
        print(f"❌ 测试AI适配器时出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 测试Qwen分析器
    try:
        from src.ai_adapter import QwenAnalyzer
        print("\n🧪 测试千问分析器...")
        qwen_analyzer = QwenAnalyzer()
        
        if qwen_analyzer.is_available():
            print("✅ 千问分析器可用")
        else:
            print("❌ 千问分析器不可用")
            return False
            
    except Exception as e:
        print(f"❌ 测试千问分析器时出错: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print("\n🎉 AI适配器配置测试通过！")
    print("💡 提示：现在系统将优先使用千问模型进行分析。")
    
    return True

if __name__ == "__main__":
    print("🎯 AI适配器配置测试")
    print("=" * 30)
    
    success = test_ai_adapter()
    
    print("\n" + "=" * 30)
    print("测试完成")