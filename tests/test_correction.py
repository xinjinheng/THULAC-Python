# coding:utf-8
import sys
import os

# Add the project root to the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import thulac

def test_correction():
    # Initialize THULAC with correction enabled
    thu1 = thulac.thulac(seg_only=True)
    thu1.enable_correction(strength='medium')
    
    # Test sentence with potential segmentation errors
    test_sentences = [
        "我去清华大学学习计算机科学与技术",
        "我爱北京天安门",
        "中华人民共和国万岁",
        "高科技产业发展迅速"
    ]
    
    print("Testing THULAC with correction enabled:")
    print("-" * 50)
    
    for i, sentence in enumerate(test_sentences):
        print(f"\nSentence {i+1}: {sentence}")
        
        # Without correction
        result_without_correction = thu1.cut(sentence, text=True, correction=False)
        print(f"Without correction: {result_without_correction}")
        
        # With correction
        result_with_correction = thu1.cut(sentence, text=True, correction=True)
        print(f"With correction:    {result_with_correction}")
    
    # Test custom correction rule
    print("\n" + "-" * 50)
    print("Testing custom correction rule:")
    
    # Add a custom rule
    custom_rule = {
        "id": "custom_rule_001",
        "pattern": "高 科技 产业",
        "replacement": "高科技 产业",
        "confidence": 0.9
    }
    thu1.add_correction_rule(custom_rule)
    
    # Test the custom rule
    sentence = "高科技产业发展迅速"
    result = thu1.cut(sentence, text=True, correction=True)
    print(f"Sentence: {sentence}")
    print(f"With custom rule: {result}")
    
    # Check correction log
    correction_log = thu1.get_correction_log()
    print("\n" + "-" * 50)
    print("Correction log:")
    for entry in correction_log:
        print(f"Original: {entry['original']}")
        print(f"Corrected: {entry['corrected']}")
        print(f"Corrections: {entry['corrections']}")

if __name__ == "__main__":
    test_correction()