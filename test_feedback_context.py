#coding:utf-8
"""
测试上下文感知的反馈处理系统
验证“机器学习”在不同语境下的分词边界调整
"""
import sys
import os
sys.path.append('.')
from thulac import thulac
from thulac.feedback.FeedbackProcessor import FeedbackProcessor
from thulac.feedback.AdaptiveModel import AdaptiveModel

def test_context_aware_feedback():
    print("=== 上下文感知反馈处理测试 ===")
    
    # 初始化基础分词模型
    tl = thulac(seg_only=True)
    
    # 初始化反馈处理器
    processor = FeedbackProcessor(db_path="test_feedback.db.json")
    
    # 初始化自适应模型
    adaptive_model = AdaptiveModel(base_model=tl)
    
    # 测试1: 基础分词效果
    print("\n1. 基础分词效果测试：")
    test_text1 = "机器学习模型"
    test_text2 = "机器 / 学习能力"
    test_text3 = "深度学习和机器学习都是人工智能领域的重要技术"
    
    result1 = tl.cut(test_text1)
    result2 = tl.cut(test_text2.replace(" / ", ""))  # 去掉空格
    result3 = tl.cut(test_text3)
    
    print(f"   '{test_text1}' -> {[word[0] for word in result1]}")
    print(f"   '{test_text2}' -> {[word[0] for word in result2]}")
    print(f"   '{test_text3}' -> {[word[0] for word in result3]}")
    
    # 测试2: 添加上下文反馈
    print("\n2. 添加上下文反馈：")
    
    # 反馈1：在"机器学习模型"中，"机器学习"应作为一个词（右侧上下文"模型"）
    feedback1 = {
        "type": "word_boundary",
        "content": {"phrase": "机器学习"},
        "context": {"right": "模型", "right_len": 1},  # 右侧上下文为"模型"
        "user_id": "user1"
    }
    
    # 反馈2：在"机器 / 学习能力"中，"机器"和"学习"应分开（右侧上下文"能力"）
    feedback2 = {
        "type": "word_boundary",
        "content": {"phrase": "机器学习"},
        "context": {"exclude_right": "能力", "right_len": 1},  # 排除右侧上下文"能力"
        "user_id": "user1"
    }
    
    # 处理反馈
    processor.process_feedback(feedback1)
    processor.process_feedback(feedback2)
    
    # 生成自适应规则
    rules = processor.generate_adaptive_rules()
    print(f"   生成规则数量: {len(rules)}")
    for i, rule in enumerate(rules):
        print(f"   规则{i+1}: {rule}")
    
    # 添加规则到自适应模型
    for rule in rules:
        adaptive_model.add_user_rule(rule)
    
    # 测试3: 应用自适应规则后的效果
    print("\n3. 应用自适应规则后的效果：")
    
    result1_1 = adaptive_model.apply_adaptive_rules(test_text1)
    result2_1 = adaptive_model.apply_adaptive_rules(test_text2.replace(" / ", ""))
    result3_1 = adaptive_model.apply_adaptive_rules(test_text3)
    
    print(f"   '{test_text1}' -> {[word[0] for word in result1_1]}")
    print(f"   '{test_text2}' -> {[word[0] for word in result2_1]}")
    print(f"   '{test_text3}' -> {[word[0] for word in result3_1]}")
    
    # 测试4: 批量添加反馈并生成规则
    print("\n4. 批量添加反馈测试：")
    
    # 多次添加同一反馈，提高优先级
    for _ in range(15):
        processor.process_feedback(feedback1)
    
    # 生成更新后的规则
    rules_updated = processor.generate_adaptive_rules()
    print(f"   更新后规则数量: {len(rules_updated)}")
    for i, rule in enumerate(rules_updated):
        print(f"   规则{i+1}: 优先级={rule['priority']}, 上下文={rule['context_pattern']}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    try:
        test_context_aware_feedback()
        # 清理测试文件
        if os.path.exists("test_feedback.db.json"):
            os.remove("test_feedback.db.json")
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()