import sys
import os
sys.path.append('d:\\share\\part-time\\aicode-gsb\\trae\\THULAC-Python')

from thulac.correction.correction import CorrectionModule

# Test 1: Test correction module directly with tokenized text
print("Test 1: Directly test correction module with tokenized text")
correction_module = CorrectionModule(correction_config_path=None)  # Use default config
correction_module.enable_correction()

# Test tokenized text with errors (list of tokens)
test_tokenized = [
    ['我', '爱', '北京', '天', '安门'],
    ['我', '喜欢', '计算', '机', '编程'],
    ['这', '是', '一所', '好', '大学'],
    ['高', '科技', '产业', '发展', '迅速']
]

for tokens in test_tokenized:
    original_tokens = tokens.copy()
    corrected_tokens, corrections = correction_module.correct_tokenized_text(tokens)
    print(f"Original: {' '.join(original_tokens)}")
    print(f"Corrected: {' '.join(corrected_tokens)}")
    print(f"Corrections: {corrections}")
    print()

# Test 2: Test custom correction rule
print("Test 2: Directly test custom correction rule")
correction_module2 = CorrectionModule(correction_config_path=None)
correction_module2.enable_correction()

# Add custom rule to fix "高 科技 产业" to "高科技 产业"
custom_rule = {
    'id': 'custom_rule_1',
    'pattern': ['高', '科技', '产业'],
    'replacement': ['高科技', '产业'],
    'confidence': 1.0
}
correction_module2.add_correction_rule(custom_rule)

test_tokens = ['高', '科技', '产业', '发展', '迅速']
corrected_tokens, corrections = correction_module2.correct_tokenized_text(test_tokens)
print(f"Original: {' '.join(test_tokens)}")
print(f"Corrected: {' '.join(corrected_tokens)}")
print(f"Corrections: {corrections}")
print()

# Test 3: Test correction disabled
print("Test 3: Directly test correction disabled")
correction_module3 = CorrectionModule(correction_config_path=None)
correction_module3.disable_correction()

test_tokens = ['我', '爱', '北京', '天', '安门']
corrected_tokens, corrections = correction_module3.correct_tokenized_text(test_tokens)
print(f"Original: {' '.join(test_tokens)}")
print(f"Corrected: {' '.join(corrected_tokens)}")
print(f"Corrections: {corrections}")
print()

# Test 4: Test with no errors
print("Test 4: Directly test with no errors")
correction_module4 = CorrectionModule(correction_config_path=None)
correction_module4.enable_correction()

test_tokens = ['我', '爱', '北京', '天安门']
corrected_tokens, corrections = correction_module4.correct_tokenized_text(test_tokens)
print(f"Original: {' '.join(test_tokens)}")
print(f"Corrected: {' '.join(corrected_tokens)}")
print(f"Corrections: {corrections}")
