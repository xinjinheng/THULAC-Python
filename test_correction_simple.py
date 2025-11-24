import sys
sys.path.append('d:\\share\\part-time\\aicode-gsb\\trae\\THULAC-Python')

from thulac import thulac

# Test 1: Enable correction and test
print("Test 1: Automatic correction when enabled")
thu = thulac(seg_only=True)
thu.enable_correction(strength='medium')

# Test sentences with errors
test_sentences = [
    "我爱北京天 安门",
    "我喜欢计算 机编程",
    "这是一所好 大学",
    "高 科技 产业 发展 迅速"
]

for sentence in test_sentences:
    result = thu.cut(sentence, text=True)
    print(f"Original: {sentence}")
    print(f"Corrected: {result}")
    print()

# Test 2: Test custom correction rule
print("Test 2: Custom correction rule")
thu2 = thulac(seg_only=True)
thu2.enable_correction(strength='medium')

# Add custom rule to fix "高 科技 产业" to "高科技 产业"
custom_rule = {
    'id': 'custom_rule_1',
    'pattern': '高 科技 产业',
    'replacement': '高科技 产业',
    'confidence': 1.0
}
thu2.add_correction_rule(custom_rule)

result = thu2.cut("高 科技 产业 发展 迅速", text=True)
print(f"Original: 高 科技 产业 发展 迅速")
print(f"Corrected: {result}")
print()

# Test 3: Disable correction
print("Test 3: Correction disabled")
thu3 = thulac(seg_only=True)
thu3.enable_correction(strength='medium')
thu3.disable_correction()

result = thu3.cut("我爱北京天 安门", text=True)
print(f"Original: 我爱北京天 安门")
print(f"Result: {result}")
print()

# Test 4: Manual correction parameter
print("Test 4: Manual correction parameter (override)")
thu4 = thulac(seg_only=True)

# Correction should work even when not enabled globally if parameter is True
result_with_correction = thu4.cut("我爱北京天 安门", text=True, correction=True)
result_without_correction = thu4.cut("我爱北京天 安门", text=True, correction=False)

print(f"Original: 我爱北京天 安门")
print(f"With correction: {result_with_correction}")
print(f"Without correction: {result_without_correction}")

# Test 5: Get correction log
print("\nTest 5: Correction log")
thu5 = thulac(seg_only=True)
thu5.enable_correction(strength='medium')

thu5.cut("我爱北京天 安门", text=True)
thu5.cut("我喜欢计算 机编程", text=True)

log = thu5.get_correction_log()
print(f"Total corrections: {len(log)}")
for entry in log:
    print(f"Timestamp: {entry['timestamp']}")
    print(f"Original: {entry['original']}")
    print(f"Corrected: {entry['corrected']}")
    print(f"Corrections: {entry['corrections']}")
    print()