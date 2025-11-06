import sys
print("Python版本:", sys.version)
print("当前工作目录:", sys.path[0])

# 测试导入
try:
    from thulac.multi_granularity.MultiGranularityAnalyzer import MultiGranularityAnalyzer
    print("✓ MultiGranularityAnalyzer 导入成功")
except Exception as e:
    print(f"✗ MultiGranularityAnalyzer 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("测试完成")