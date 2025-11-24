# coding:utf-8
"""
A comprehensive test for the THULAC correction module.
This script demonstrates the correction functionality with various test cases.
"""

import sys
import os
import json

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the correction module
from thulac.correction.correction import CorrectionModule, ErrorPatternManager

# Test 1: Basic error pattern matching
print("=== Test 1: Basic Error Pattern Matching ===")
print()

# Initialize correction module
correction = CorrectionModule()

# Test with different tokenized texts
test_cases = [
    # (original_tokens, expected_corrected_tokens)
    (["我", "去", "清华", "大", "学", "学习"], ["我", "去", "清华", "大学", "学习"]),
    (["我爱", "北京", "天", "安门"], ["我爱", "北京", "天安门"]),
    (["计算", "机", "科学", "与", "技术"], ["计算机", "科学", "与", "技术"]),
    (["高", "科技", "产业", "发展"], ["高科技", "产业", "发展"]),
]

for i, (original, expected) in enumerate(test_cases):
    print(f"Test case {i+1}:")
    print(f"Original: {original}")
    
    # Apply correction
    corrected, corrections = correction.correct_tokenized_text(original)
    
    print(f"Corrected: {corrected}")
    print(f"Expected: {expected}")
    print(f"Match: {corrected == expected}")
    
    if corrections:
        print(f"Corrections made: {len(corrections)}")
        for corr in corrections:
            print(f"  - {corr['original']} → {corr['corrected']} (confidence: {corr['confidence']})")
    print()

# Test 2: Custom rule application
print("=== Test 2: Custom Rule Application ===")
print()

# Create a new correction instance for custom rule test
correction_custom = CorrectionModule()

# Add a custom rule
custom_rule = {
    "id": "custom_rule_001",
    "pattern": "高 科技 产业",
    "replacement": "高科技产业",
    "confidence": 0.9
}

added = correction_custom.add_correction_rule(custom_rule)
print(f"Custom rule added: {added}")

# Test the custom rule
test_text = ["高", "科技", "产业", "发展", "迅速"]
corrected, corrections = correction_custom.correct_tokenized_text(test_text)
print(f"Original: {test_text}")
print(f"Corrected: {corrected}")
if corrections:
    print(f"Custom rule applied: {corrections[0]['reason']}")
print()

# Test 3: Error pattern manager
print("=== Test 3: Error Pattern Manager ===")
print()

# Create error pattern manager
epm = ErrorPatternManager("thulac/correction/error_patterns.json")
print(f"Loaded patterns: {len(epm.error_patterns)}")

# Add a new pattern
new_pattern = {
    "id": "pattern_004",
    "error": ["北", "京"],
    "correct": ["北京"],
    "trigger_conditions": [{"type": "adjacent_words", "words": ["北", "京"]}],
    "correction_rule": "merge_adjacent",
    "confidence": 0.95
}
added = epm.add_pattern(new_pattern)
print(f"New pattern added: {added}")
print(f"Total patterns now: {len(epm.error_patterns)}")

# Test pattern matching
test_match = ["我", "爱", "北", "京", "天", "安门"]
matching = epm.find_matching_patterns(test_match)
print(f"Matching patterns found: {len(matching)}")
for match in matching:
    print(f"  - Pattern {match['pattern']['id']} at positions {match['start_index']}-{match['end_index']}")
print()

# Test 4: Context feature extraction
print("=== Test 4: Context Feature Extraction ===")
print()

from thulac.correction.correction import ContextFeatureExtractor

# Create feature extractor
feature_extractor = ContextFeatureExtractor()

# Test feature extraction
test_tokens = ["我", "去", "清华", "大", "学", "学习"]

for i, token in enumerate(test_tokens):
    features = feature_extractor.extract_features(test_tokens, i)
    print(f"Token {i} ({token}) features:")
    for key, value in features.items():
        print(f"  {key}: {value}")
    print()

print("=== All tests completed! ===")

# Usage example
print("\n=== Usage Example ===")
print("To use the correction module with THULAC:")
print()
print("import thulac")
print()
print("# Initialize THULAC with correction enabled")
print("thu = thulac.thulac(seg_only=True)")
print("thu.enable_correction(strength='medium')")
print()
print("# Use with correction")
print("result = thu.cut('高 科技 产业 发展 迅速', text=True, correction=True)")
print()
print("# Add custom rules")
print("custom_rule = {")
print('  "id": "custom_rule_001",')
print('  "pattern": "高 科技 产业",')
print('  "replacement": "高科技产业",')
print('  "confidence": 0.9')
print("}")
print("thu.add_correction_rule(custom_rule)")
