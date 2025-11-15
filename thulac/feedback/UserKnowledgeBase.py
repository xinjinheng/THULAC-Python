#coding:utf-8
"""
用户反馈知识库
记录用户对分词结果的修改
"""
import json
import os
import time

class UserKnowledgeBase:
    def __init__(self, db_path="user_feedback.db.json"):
        self.db_path = db_path
        self.feedback_data = self._load_db()
    
    def _load_db(self):
        """
        加载知识库
        """
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                pass
        return {
            "word_boundary": {},  # 词边界调整记录
            "pos_correction": {},  # 词性修正记录
            "new_words": {},  # 领域新词记录
            "conflicts": []  # 冲突反馈记录
        }
    
    def _save_db(self):
        """
        保存知识库
        """
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(self.feedback_data, f, ensure_ascii=False, indent=2)
    
    def add_feedback(self, feedback_type, content, context=None, user_id=None):
        """
        添加用户反馈
        """
        feedback_entry = {
            "content": content,
            "context": context,
            "user_id": user_id,
            "timestamp": time.time(),
            "count": 1
        }
        
        if feedback_type == "word_boundary":
            phrase = content.get("phrase", "")
            if not phrase:
                return
            if phrase in self.feedback_data["word_boundary"]:
                self.feedback_data["word_boundary"][phrase]["count"] += 1
            else:
                self.feedback_data["word_boundary"][phrase] = feedback_entry
        
        elif feedback_type == "pos_correction":
            word = content.get("word", "")
            if not word:
                return
            if word in self.feedback_data["pos_correction"]:
                self.feedback_data["pos_correction"][word]["count"] += 1
            else:
                self.feedback_data["pos_correction"][word] = feedback_entry
        
        elif feedback_type == "new_words":
            word = content.get("word", "")
            if not word:
                return
            if word in self.feedback_data["new_words"]:
                self.feedback_data["new_words"][word]["count"] += 1
            else:
                self.feedback_data["new_words"][word] = feedback_entry
        
        self._save_db()
    
    def get_feedback_stats(self):
        """
        获取反馈统计信息
        """
        stats = {
            "word_boundary_count": len(self.feedback_data["word_boundary"]),
            "pos_correction_count": len(self.feedback_data["pos_correction"]),
            "new_words_count": len(self.feedback_data["new_words"]),
            "conflicts_count": len(self.feedback_data["conflicts"])
        }
        return stats
    
    def get_frequent_feedback(self, threshold=10):
        """
        获取高频反馈
        """
        frequent = {
            "word_boundary": [],
            "pos_correction": [],
            "new_words": []
        }
        
        for phrase, entry in self.feedback_data["word_boundary"].items():
            if entry["count"] >= threshold:
                frequent["word_boundary"].append((phrase, entry))
        
        for word, entry in self.feedback_data["pos_correction"].items():
            if entry["count"] >= threshold:
                frequent["pos_correction"].append((word, entry))
        
        for word, entry in self.feedback_data["new_words"].items():
            if entry["count"] >= threshold:
                frequent["new_words"].append((word, entry))
        
        return frequent
    
    def get_low_frequency_feedback(self, min_threshold=3, max_threshold=9):
        """
        获取低频反馈
        """
        low_freq = {
            "word_boundary": [],
            "pos_correction": [],
            "new_words": []
        }
        
        for phrase, entry in self.feedback_data["word_boundary"].items():
            if min_threshold <= entry["count"] <= max_threshold:
                low_freq["word_boundary"].append((phrase, entry))
        
        for word, entry in self.feedback_data["pos_correction"].items():
            if min_threshold <= entry["count"] <= max_threshold:
                low_freq["pos_correction"].append((word, entry))
        
        for word, entry in self.feedback_data["new_words"].items():
            if min_threshold <= entry["count"] <= max_threshold:
                low_freq["new_words"].append((word, entry))
        
        return low_freq
