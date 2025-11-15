#coding:utf-8
"""
用户反馈处理器
处理用户对分词结果的修改
"""
import time
from .UserKnowledgeBase import UserKnowledgeBase

class FeedbackProcessor:
    def __init__(self, db_path="user_feedback.db.json"):
        self.knowledge_base = UserKnowledgeBase(db_path)
    
    def process_feedback(self, feedback):
        """
        处理用户反馈
        :param feedback: 反馈数据
        """
        feedback_type = feedback.get("type", "")
        content = feedback.get("content", {})
        context = feedback.get("context", None)
        user_id = feedback.get("user_id", None)
        
        if not feedback_type or not content:
            return False
        
        self.knowledge_base.add_feedback(feedback_type, content, context, user_id)
        
        # 根据反馈类型和频率决定后续动作
        stats = self.knowledge_base.get_feedback_stats()
        
        return True
    
    def get_processing_strategy(self, feedback_entry):
        """
        获取反馈处理策略
        """
        count = feedback_entry.get("count", 0)
        
        if count > 10:
            return "update_dict"  # 直接更新用户词典
        elif 3 <= count <= 10:
            return "fine_tune"  # 触发模型微调
        else:
            return "monitor"  # 继续观察
    
    def generate_adaptive_rules(self):
        """
        从知识库生成自适应规则
        """
        adaptive_rules = []
        
        # 生成词边界规则
        for phrase, entry in self.knowledge_base.feedback_data["word_boundary"].items():
            context = entry.get("context", {})
            context_pattern = {}
            
            if context:
                # 提取上下文特征
                left_context = context.get("left", "")
                right_context = context.get("right", "")
                exclude_left = context.get("exclude_left", "")
                exclude_right = context.get("exclude_right", "")
                left_len = context.get("left_len", 1)
                right_len = context.get("right_len", 1)
                
                if left_context:
                    context_pattern["left"] = left_context
                if right_context:
                    context_pattern["right"] = right_context
                if exclude_left:
                    context_pattern["exclude_left"] = exclude_left
                if exclude_right:
                    context_pattern["exclude_right"] = exclude_right
                if left_len:
                    context_pattern["left_len"] = left_len
                if right_len:
                    context_pattern["right_len"] = right_len
            
            # 创建规则
            rule = {
                "type": "word_boundary",
                "pattern": phrase,
                "action": "merge",
                "context_pattern": context_pattern,
                "priority": entry.get("count", 0)  # 优先级基于反馈次数
            }
            
            adaptive_rules.append(rule)
        
        # 生成新词规则
        for word, entry in self.knowledge_base.feedback_data["new_words"].items():
            rule = {
                "type": "new_words",
                "pattern": word,
                "action": "add",
                "priority": entry.get("count", 0)
            }
            adaptive_rules.append(rule)
        
        # 生成词性修正规则
        for word, entry in self.knowledge_base.feedback_data["pos_correction"].items():
            pos = entry.get("content", {}).get("pos", "")
            if pos:
                rule = {
                    "type": "pos_correction",
                    "pattern": word,
                    "action": pos,
                    "priority": entry.get("count", 0)
                }
                adaptive_rules.append(rule)
        
        # 按优先级排序
        adaptive_rules.sort(key=lambda x: x["priority"], reverse=True)
        
        return adaptive_rules
    
    def generate_feedback_report(self):
        """
        生成反馈报告
        """
        stats = self.knowledge_base.get_feedback_stats()
        frequent = self.knowledge_base.get_frequent_feedback()
        low_freq = self.knowledge_base.get_low_frequency_feedback()
        
        report = {
            "timestamp": time.time(),
            "stats": stats,
            "frequent_feedback": frequent,
            "low_frequency_feedback": low_freq
        }
        
        return report
