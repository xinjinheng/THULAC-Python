#coding:utf-8
"""
多粒度词法分析与语义角色联动系统
支持从字符级、词级到短语级的多粒度分词体系
"""

from ..character.CBTaggingDecoder import CBTaggingDecoder
from ..base.Dat import Dat
from ..manage.Postprocesser import Postprocesser
import re

class MultiGranularityAnalyzer:
    def __init__(self, model_path=None, granularity_levels=["base", "compound", "collocation"]):
        """
        初始化多粒度分析器
        :param model_path: 模型路径
        :param granularity_levels: 支持的粒度层级列表
        """
        self.model_path = model_path
        self.granularity_levels = granularity_levels
        self.prefix = self.__set_prefix()
        
        # 初始化不同粒度的分词器
        self.analyzers = {}
        self.__init_analyzers()
        
        # 语义角色映射表
        self.semantic_role_map = self.__load_semantic_roles()
        
        # 动态粒度切换阈值
        self.complexity_threshold = 0.7  # 语义复杂度阈值，超过则使用细粒度
        
    def __set_prefix(self):
        """设置模型文件前缀"""
        if self.model_path is not None:
            prefix = self.model_path
            if prefix[-1] != "/":
                prefix += "/"
            return prefix
        else:
            import os
            return os.path.dirname(os.path.realpath(__file__)) + "/../models/"
    
    def __init_analyzers(self):
        """初始化不同粒度的分析器"""
        # 基础词粒度
        self.analyzers["base"] = CBTaggingDecoder()
        self.analyzers["base"].init(self.prefix + "model_c_model.bin", 
                                     self.prefix + "model_c_dat.bin", 
                                     self.prefix + "model_c_label.txt")
        self.analyzers["base"].threshold = 10000
        
        # 复合词粒度（使用更宽松的阈值）
        self.analyzers["compound"] = CBTaggingDecoder()
        self.analyzers["compound"].init(self.prefix + "model_c_model.bin", 
                                         self.prefix + "model_c_dat.bin", 
                                         self.prefix + "model_c_label.txt")
        self.analyzers["compound"].threshold = 5000  # 更低的阈值，允许更长的词
        
        # 固定搭配粒度（加载搭配词典）
        self.analyzers["collocation"] = CBTaggingDecoder()
        self.analyzers["collocation"].init(self.prefix + "model_c_model.bin", 
                                            self.prefix + "model_c_dat.bin", 
                                            self.prefix + "model_c_label.txt")
        self.analyzers["collocation"].threshold = 8000
        
        # 加载搭配词典
        self.collocation_dict = Postprocesser(self.prefix + "collocation.dat", "coll", False)
    
    def __load_semantic_roles(self):
        """加载语义角色映射表"""
        # 简单的语义角色映射示例，实际应从文件加载
        return {
            "施事": ["n", "np", "ns", "ni", "nh"],  # 名词及名词短语作为施事
            "受事": ["n", "np", "ns", "ni", "nh"],  # 名词及名词短语作为受事
            "工具": ["n", "np"],  # 名词及名词短语作为工具
            "时间": ["t"],  # 时间词作为时间角色
            "地点": ["ns", "s"]  # 地名作为地点角色
        }
    
    def __calculate_semantic_complexity(self, text):
        """计算文本的语义复杂度"""
        # 简单的复杂度计算：专业术语密度、句子长度、词性多样性等
        # 这里使用简单的实现，实际应更复杂
        term_pattern = re.compile(r"[a-zA-Z0-9]+|[\u4e00-\u9fa5]{4,}")  # 专业术语或长词
        terms = term_pattern.findall(text)
        term_density = len(terms) / len(text) if len(text) > 0 else 0
        
        # 句子长度
        sentence_length = len(text)
        
        # 综合复杂度得分
        complexity = term_density * 0.6 + min(sentence_length / 100, 1) * 0.4
        return complexity
    
    def __get_auto_granularity(self, text):
        """根据文本复杂度自动选择粒度"""
        complexity = self.__calculate_semantic_complexity(text)
        if complexity > self.complexity_threshold:
            return "base"  # 高复杂度使用细粒度
        else:
            return "compound"  # 低复杂度使用粗粒度
    
    def segment(self, text, granularity=None, with_semantic=False):
        """
        多粒度分词
        :param text: 输入文本
        :param granularity: 指定粒度（base/compound/collocation），None则自动选择
        :param with_semantic: 是否返回语义角色
        :return: 分词结果，带词性和语义角色
        """
        if granularity is None:
            granularity = self.__get_auto_granularity(text)
        
        if granularity not in self.analyzers:
            raise ValueError(f"Unsupported granularity: {granularity}")
        
        # 使用相应粒度的分析器进行分词
        analyzer = self.analyzers[granularity]
        analyzer.sequence = text
        analyzer.len = len(text)
        
        # 执行解码
        analyzer.dp()
        
        # 获取分词结果
        result = analyzer.result
        
        # 后处理：固定搭配
        if granularity == "collocation" and self.collocation_dict:
            self.collocation_dict.adjustTag(result)
        
        # 添加语义角色
        if with_semantic:
            result_with_semantic = []
            for word, _, pos in result:
                roles = []
                for role, pos_list in self.semantic_role_map.items():
                    if pos in pos_list:
                        roles.append(role)
                result_with_semantic.append((word, pos, roles))
            return result_with_semantic
        
        return result
    
    def set_granularity_threshold(self, threshold):
        """设置动态粒度切换阈值"""
        self.complexity_threshold = threshold
    
    def add_custom_collocation(self, collocation, tag="coll"):
        """添加自定义固定搭配"""
        # 这里需要实现动态添加搭配到词典的功能
        # 实际实现应考虑更新DAT树
        pass