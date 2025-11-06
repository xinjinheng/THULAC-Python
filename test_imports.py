import sys
print("Python版本:", sys.version)
print("当前工作目录:", sys.path[0])

# 测试导入所有新模块
modules_to_test = [
    "thulac.multi_granularity.MultiGranularityAnalyzer",
    "thulac.adversarial.AdversarialAdapter",
    "thulac.streaming.StreamingAnalyzer",
    "thulac.diagnosis.ErrorDiagnosisSystem",
    "thulac.style.StyleAdaptiveAnalyzer"
]

for module_name in modules_to_test:
    try:
        module = __import__(module_name, fromlist=[''])
        print(f"✓ {module_name} 导入成功")
    except Exception as e:
        print(f"✗ {module_name} 导入失败: {e}")
        import traceback
        traceback.print_exc()

print("所有测试完成")