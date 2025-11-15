#coding:utf-8
"""
OCR文本处理器
过滤低可信度字符，修正模糊片段
"""
import re

class OCRProcessor:
    def __init__(self):
        # 常见易混淆字符映射
        self.confusion_map = {
            "0": ["O", "o"],
            "1": ["I", "l", "一"],
            "2": ["Z", "z"],
            "3": ["E", "e"],
            "4": ["A", "a"],
            "5": ["S", "s"],
            "6": ["b"],
            "7": ["T", "t"],
            "8": ["B", "&"],
            "9": ["g", "q"],
            "张": ["张", "张"],
            "三": ["三", "二", "王"],
            "李": ["李", "季"],
            "四": ["四", "西"]
        }
    
    def filter_low_confidence(self, text, confidence_scores=None, threshold=0.8):
        """
        根据置信度过滤低可信度字符
        :param text: OCR识别文本
        :param confidence_scores: 每个字符的置信度分数列表
        :param threshold: 置信度阈值
        :return: 过滤后的文本
        """
        if confidence_scores is None or len(confidence_scores) != len(text):
            return text
        
        filtered_chars = []
        for char, score in zip(text, confidence_scores):
            if score >= threshold:
                filtered_chars.append(char)
            else:
                filtered_chars.append("*")  # 用*替换低置信度字符
        
        return "".join(filtered_chars)
    
    def correct_confusion_chars(self, text, context=None):
        """
        修正模糊片段和易混淆字符
        :param text: 文本
        :param context: 上下文信息
        :return: 修正后的文本
        """
        corrected_text = text
        
        # 简单的上下文无关修正
        for target, confusions in self.confusion_map.items():
            for confusion in confusions:
                corrected_text = corrected_text.replace(confusion, target)
        
        # 结合上下文的修正（简单实现）
        if context:
            # 例如：如果上下文有"公司"，则"苹果"更可能是公司
            if "公司" in context and "苹果" in corrected_text:
                corrected_text = corrected_text.replace("苹果", "苹果")  # 这里可以更智能
        
        return corrected_text
    
    def process(self, text, confidence_scores=None, context=None):
        """
        完整处理流程
        """
        # 过滤低置信度字符
        filtered_text = self.filter_low_confidence(text, confidence_scores)
        
        # 修正模糊片段
        corrected_text = self.correct_confusion_chars(filtered_text, context)
        
        return {
            "text": corrected_text,
            "original_text": text,
            "filtered_text": filtered_text
        }
