#coding:utf-8
"""
跨模态语义对齐模型
将不同来源的分词结果映射到统一语义空间
"""
from abc import ABC, abstractmethod

class SemanticAligner(ABC):
    """
    语义对齐抽象类
    """
    @abstractmethod
    def align(self, modal1_results, modal2_results, **kwargs):
        """
        对齐两个模态的分词结果
        """
        pass
    
    @abstractmethod
    def disambiguate(self, word, context):
        """
        消除同词异义歧义
        """
        pass

class BasicSemanticAligner(SemanticAligner):
    """
    基础语义对齐实现
    """
    def __init__(self):
        # 预定义的歧义映射
        self.disambiguation_map = {
            "苹果": {
                "水果": {"上下文": ["吃", "甜", "果实", "果园"], "领域": ["食品", "农业"]},
                "公司": {"上下文": ["手机", "电脑", "科技", "公司"]}
            },
            "银行": {
                "金融": {"上下文": ["钱", "贷款", "存款", "利息"], "领域": ["金融", "经济"]},
                "河流": {"上下文": ["河", "水", "岸", "流淌"]}
            },
            "中文": {
                "语言": {"上下文": ["学习", "说", "写", "语法"]},
                "软件": {"上下文": ["系统", "界面", "设置"]}
            }
        }
    
    def align(self, modal1_results, modal2_results, **kwargs):
        """
        简单的基于词汇匹配的对齐
        """
        aligned_results = []
        
        # 合并两个模态的分词结果
        all_words = list(set(modal1_results + modal2_results))
        
        # 简单的时间戳对齐（示例）
        for word in all_words:
            aligned_results.append({
                "word": word,
                "sources": [],
                "timestamp": None
            })
        
        return aligned_results
    
    def disambiguate(self, word, context):
        """
        基于上下文的歧义消除
        """
        if word not in self.disambiguation_map:
            return word, "general"
        
        senses = self.disambiguation_map[word]
        
        # 计算每个义项的匹配度
        max_score = 0
        best_sense = "general"
        
        for sense, conditions in senses.items():
            score = 0
            
            # 上下文匹配
            if "上下文" in conditions:
                for ctx_word in conditions["上下文"]:
                    if ctx_word in context:
                        score += 1
            
            # 领域匹配
            if "领域" in conditions:
                for domain in conditions["领域"]:
                    if domain in context:
                        score += 2
            
            if score > max_score:
                max_score = score
                best_sense = sense
        
        return word, best_sense
    
    def process(self, multimodal_results, context=None):
        """
        完整处理流程
        """
        if context is None:
            context = ""
        
        aligned_results = []
        
        # 合并所有模态的分词结果
        all_words = []
        for modal, results in multimodal_results.items():
            all_words.extend(results)
        
        # 消除歧义
        for word in all_words:
            disambiguated_word, sense = self.disambiguate(word, context)
            aligned_results.append({
                "word": disambiguated_word,
                "sense": sense
            })
        
        return aligned_results
