#coding:utf-8
"""
隐私保护分词器
对敏感词进行脱敏处理
"""
import re

class PrivacyPreservingTokenizer:
    def __init__(self, base_tokenizer):
        self.base_tokenizer = base_tokenizer
        
        # 敏感词类型和正则表达式
        self.sensitive_patterns = {
            "ID": re.compile(r"\d{15}|\d{18}"),  # 身份证号
            "phone": re.compile(r"1[3-9]\d{9}"),  # 手机号
            "email": re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")  # 邮箱
        }
        
        # 病历相关术语
        self.medical_terms = {
            "糖尿病", "高血压", "心脏病", "癌症", "艾滋病",
            "手术", "治疗", "诊断", "病历", "处方"
        }
    
    def desensitize(self, text):
        """
        脱敏处理
        """
        desensitized_text = text
        
        # 脱敏预定义的敏感模式
        for sensitive_type, pattern in self.sensitive_patterns.items():
            desensitized_text = pattern.sub(f"[{sensitive_type}]", desensitized_text)
        
        # 脱敏病历术语
        for term in self.medical_terms:
            desensitized_text = desensitized_text.replace(term, f"[病症]")
        
        return desensitized_text
    
    def tokenize_with_privacy(self, text):
        """
        隐私保护分词
        """
        # 先脱敏
        desensitized_text = self.desensitize(text)
        
        # 然后分词
        tokens = self.base_tokenizer.cut(desensitized_text)
        
        # 确保脱敏后分词逻辑不变
        processed_tokens = []
        for token in tokens:
            word = token[0]
            pos = token[2]
            
            # 保持脱敏标记的分词结构
            if word.startswith("[") and word.endswith("]"):
                # 脱敏词保持原结构
                processed_tokens.append((word, "_", pos))
            else:
                processed_tokens.append(token)
        
        return processed_tokens
    
    def add_sensitive_pattern(self, sensitive_type, pattern):
        """
        添加自定义敏感模式
        """
        self.sensitive_patterns[sensitive_type] = re.compile(pattern)
    
    def add_sensitive_term(self, term, category="自定义"):
        """
        添加自定义敏感术语
        """
        if category == "medical":
            self.medical_terms.add(term)
        else:
            # 添加为普通敏感词
            self.sensitive_patterns[category] = re.compile(re.escape(term))
    
    def cut(self, text):
        """
        统一分词接口
        """
        return self.tokenize_with_privacy(text)
