# coding=utf-8
import thulac

def test_correction():
    """测试纠错功能"""
    thu = thulac.thulac(seg_only=True)
    
    # 测试单个文本纠错
    test_text = "今天我门去公园玩，地天气真得不错。"
    corrected_text = thu.correct(test_text)
    print(f"原文: {test_text}")
    print(f"纠错后: {corrected_text}")
    print()
    
    # 测试批量纠错
    test_texts = [
        "我门一起去吃饭",
        "你门明天有空吗",
        "他门昨天去了北京"
    ]
    corrected_texts = thu.correct_batch(test_texts)
    print("批量纠错测试:")
    for i, (original, corrected) in enumerate(zip(test_texts, corrected_texts), 1):
        print(f"{i}. 原文: {original}")
        print(f"   纠错后: {corrected}")
    print()
    
    # 测试空输入
    empty_result = thu.correct("")
    print(f"空输入测试: {empty_result}")
    
    # 测试批量空输入
    empty_batch_result = thu.correct_batch([])
    print(f"批量空输入测试: {empty_batch_result}")

if __name__ == "__main__":
    test_correction()