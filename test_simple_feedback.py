#coding:utf-8
"""
简单测试上下文感知反馈处理系统
"""
import sys
import os
sys.path.append('.')

# 直接测试核心模块，不依赖thulac主模块
try:
    from thulac.feedback.FeedbackProcessor import FeedbackProcessor
    from thulac.feedback.UserKnowledgeBase import UserKnowledgeBase
    print("✓ 成功导入反馈处理模块")
except Exception as e:
    print(f"✗ 导入反馈处理模块失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

def test_user_knowledge_base():
    """测试用户知识库"""
    print("\n=== 测试用户知识库 ===")
    
    # 初始化知识库
    ukb = UserKnowledgeBase(db_path="test_ukb.db.json")
    
    # 测试添加反馈
    feedback1 = {"phrase": "机器学习"}
    ukb.add_feedback("word_boundary", feedback1, context={"right": "模型", "right_len": 1}, user_id="user1")
    
    feedback2 = {"phrase": "机器学习"}
    ukb.add_feedback("word_boundary", feedback2, context={"exclude_right": "能力", "right_len": 1}, user_id="user1")
    
    # 测试查询反馈
    stats = ukb.get_feedback_stats()
    print(f"反馈统计: {stats}")
    
    frequent = ukb.get_frequent_feedback()
    print(f"高频反馈: {frequent}")
    
    # 清理
    if os.path.exists("test_ukb.db.json"):
        os.remove("test_ukb.db.json")
    
    return True

def test_feedback_processor():
    """测试反馈处理器"""
    print("\n=== 测试反馈处理器 ===")
    
    fp = FeedbackProcessor(db_path="test_fp.db.json")
    
    # 添加反馈
    feedbacks = [
        {
            "type": "word_boundary",
            "content": {"phrase": "机器学习"},
            "context": {"right": "模型", "right_len": 1},
            "user_id": "user1"
        },
        {
            "type": "word_boundary",
            "content": {"phrase": "深度学习"},
            "context": {"left": "人工智能", "left_len": 1},
            "user_id": "user1"
        }
    ]
    
    for i, fb in enumerate(feedbacks):
        success = fp.process_feedback(fb)
        print(f"反馈{i+1}处理: {'成功' if success else '失败'}")
    
    # 生成规则
    rules = fp.generate_adaptive_rules()
    print(f"生成规则数量: {len(rules)}")
    
    for i, rule in enumerate(rules):
        print(f"规则{i+1}: 类型={rule['type']}, 模式={rule['pattern']}, 上下文={rule['context_pattern']}, 优先级={rule['priority']}")
    
    # 清理
    if os.path.exists("test_fp.db.json"):
        os.remove("test_fp.db.json")
    
    return True

def main():
    print("=== 简单反馈处理系统测试 ===")
    
    try:
        # 测试用户知识库
        test_user_knowledge_base()
        
        # 测试反馈处理器
        test_feedback_processor()
        
        print("\n✅ 所有测试通过!")
        return True
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    main()