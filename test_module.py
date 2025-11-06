#coding:utf-8
"""
测试各个新模块是否能正常导入
"""

import sys
import os

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("测试模块导入...")
print()

# 测试1：多粒度分析器
print("1. 测试MultiGranularityAnalyzer...")
try:
    from thulac.multi_granularity.MultiGranularityAnalyzer import MultiGranularityAnalyzer
    print("   ✓ 导入成功")
    
    # 测试初始化
    analyzer = MultiGranularityAnalyzer()
    print("   ✓ 初始化成功")
    
    # 测试简单分词
    text = "我爱自然语言处理"
    result = analyzer.segment(text, granularity="base")
    print(f"   ✓ 分词成功：{result}")
    
except Exception as e:
    print(f"   ✗ 失败：{e}")
    import traceback
    traceback.print_exc()

print()

# 测试2：流式分析器
print("2. 测试StreamingAnalyzer...")
try:
    from thulac.streaming.StreamingAnalyzer import StreamingAnalyzer
    print("   ✓ 导入成功")
    
    # 测试初始化
    analyzer = StreamingAnalyzer()
    print("   ✓ 初始化成功")
    
except Exception as e:
    print(f"   ✗ 失败：{e}")
    import traceback
    traceback.print_exc()

print()

# 测试3：错误诊断系统
print("3. 测试ErrorDiagnosisSystem...")
try:
    from thulac.diagnosis.ErrorDiagnosisSystem import ErrorDiagnosisSystem
    print("   ✓ 导入成功")
    
    # 测试初始化
    eds = ErrorDiagnosisSystem()
    print("   ✓ 初始化成功")
    
except Exception as e:
    print(f"   ✗ 失败：{e}")
    import traceback
    traceback.print_exc()

print()

# 测试4：跨文体分析器
print("4. 测试StyleAdaptiveAnalyzer...")
try:
    from thulac.style.StyleAdaptiveAnalyzer import StyleAdaptiveAnalyzer
    print("   ✓ 导入成功")
    
    # 测试初始化
    analyzer = StyleAdaptiveAnalyzer()
    print("   ✓ 初始化成功")
    
except Exception as e:
    print(f"   ✗ 失败：{e}")
    import traceback
    traceback.print_exc()

print()

# 测试5：对抗学习适配器
print("5. 测试AdversarialAdapter...")
try:
    from thulac.adversarial.AdversarialAdapter import AdversarialAdapter
    print("   ✓ 导入成功")
    
except Exception as e:
    print(f"   ✗ 失败：{e}")
    import traceback
    traceback.print_exc()

print()
print("所有测试完成！")