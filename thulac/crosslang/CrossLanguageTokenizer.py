#coding:utf-8
"""
跨语言分词器
处理中英、中日等混合文本
"""
import re
from ..character.CBTaggingDecoder import CBTaggingDecoder

try:
    import nltk
    from nltk.tokenize import word_tokenize
    nltk_available = True
except ImportError:
    nltk_available = False

class CrossLanguageTokenizer:
    def __init__(self, base_tokenizer):
        self.base_tokenizer = base_tokenizer  # THULAC中文分词器
        self.pinyin_pattern = re.compile(r"[a-zA-Z]+|à-üAO]+")  # 拼音模式
        # 初始化语义关联器
        from .SemanticAssociator import SemanticAssociator
        self.semantic_associator = SemanticAssociator()
    
    def tokenize(self, text):
        """
        跨语言分词
        改进：处理多语言嵌套和语义绑定的情况
        """
        # 首先检测语言片段
        from .LanguageDetector import LanguageDetector
        detector = LanguageDetector()
        segments = detector.detect_language_segments(text)
        
        tokenized_results = []
        
        # 处理特殊情况：中文术语与英文缩写的绑定（如 "新冠 COVID-19"）
        i = 0
        while i < len(segments):
            segment, lang = segments[i]
            
            # 检查当前片段是否为中文，且下一个片段是英文缩写或数字
            if lang == "zh" and i + 1 < len(segments):
                next_segment, next_lang = segments[i+1]
                # 判断是否为英文缩写或数字（通常长度较短，有数字或大写字母）
                is_abbreviation = (next_lang == "en" and (len(next_segment) <= 10 and 
                                                          (re.search(r'[0-9]', next_segment) or 
                                                           re.search(r'[A-Z]{2,}', next_segment))))
                
                if is_abbreviation:
                    # 将中文术语和英文缩写作为一个语义单元处理
                    combined_text = segment + " " + next_segment
                    # 分别分词但标记为关联
                    zh_tokens = self.base_tokenizer.cut(segment)
                    en_tokens = word_tokenize(next_segment) if nltk_available else next_segment.split()
                    
                    # 添加中文术语
                    tokenized_results.extend(zh_tokens)
                    # 添加英文缩写并标记为与前一个中文术语关联
                    for en_token in en_tokens:
                        tokenized_results.append((en_token, "_", "en_associated"))
                    
                    i += 2  # 跳过下一个片段
                    continue
            
            # 正常处理
            if lang == "zh":
                tokens = self.base_tokenizer.cut(segment)
                tokenized_results.extend(tokens)
            elif lang == "en":
                if nltk_available:
                    tokens = word_tokenize(segment)
                    for token in tokens:
                        tokenized_results.append((token, "_", "en"))
                else:
                    english_tokens = segment.split()
                    for token in english_tokens:
                        tokenized_results.append((token, "_", "en"))
            elif lang == "ja":
                tokenized_results.append((segment, "_", "ja"))
            elif lang == "num":
                tokenized_results.append((segment, "_", "m"))
            elif lang == "punct":
                tokenized_results.append((segment, "_", "w"))
            else:
                tokenized_results.append((segment, "_", "x"))
            
            i += 1
        
        return tokenized_results
    
    def handle_pinyin_mixing(self, text):
        """
        处理中文与拼音混杂的情况
        """
        # 简单实现：将拼音作为独立词
        pinyin_segments = self.pinyin_pattern.split(text)
        non_pinyin_segments = self.pinyin_pattern.findall(text)
        
        result = []
        i = 0
        while i < len(pinyin_segments) or i < len(non_pinyin_segments):
            if i < len(pinyin_segments) and pinyin_segments[i]:
                # 中文部分分词
                result.extend(self.base_tokenizer.cut(pinyin_segments[i]))
            
            if i < len(non_pinyin_segments):
                # 拼音部分作为独立词
                result.append((non_pinyin_segments[i], "_", "py"))
            
            i += 1
        
        return result
    
    def cut(self, text):
        """
        统一分词接口
        """
        # 检查是否有拼音混杂
        has_pinyin = bool(self.pinyin_pattern.search(text))
        
        if has_pinyin:
            return self.handle_pinyin_mixing(text)
        else:
            return self.tokenize(text)
