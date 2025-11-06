#coding:utf-8
"""
跨文体自适应的词法分析增强系统
针对不同文体定制专属词法分析策略
"""

from .. import thulac as thulac_base
from ..multi_granularity.MultiGranularityAnalyzer import MultiGranularityAnalyzer
from ..manage.Postprocesser import Postprocesser
import re
import collections
import numpy as np

class StyleAdaptiveAnalyzer:
    def __init__(self, model_path=None):
        """
        初始化跨文体分析器
        :param model_path: 模型路径
        """
        self.model_path = model_path
        self.prefix = self.__set_prefix()
        
        # 文体类型定义
        self.style_types = {
            "news": "新闻",
            "novel": "小说",
            "weibo": "微博",
            "paper": "论文",
            "other": "其他"
        }
        
        # 文体特征库
        self.style_features = self.__load_style_features()
        
        # 文体专属分析策略
        self.style_strategies = self.__init_style_strategies()
        
        # 用户自定义文体规则
        self.custom_style_rules = []
        
        # 初始化基础分析器
        self.base_analyzer = thulac_base(model_path=model_path)
        self.granular_analyzer = MultiGranularityAnalyzer(model_path=model_path)
    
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
    
    def __load_style_features(self):
        """
        加载文体特征库
        包含每种文体的特征模板
        """
        return {
            "news": {
                "text_length": (50, 500),
                "sentence_complexity": 0.6,
                "special_symbol_density": 0.05,
                "keywords": ["报道", "记者", "消息", "本报讯", "新华网"]
            },
            "novel": {
                "text_length": (100, 1000),
                "sentence_complexity": 0.8,
                "special_symbol_density": 0.02,
                "keywords": ["说道", "心想", "忽然", "只见", "原来"]
            },
            "weibo": {
                "text_length": (10, 200),
                "sentence_complexity": 0.3,
                "special_symbol_density": 0.15,
                "keywords": ["#", "@", "转发", "评论", "点赞", "表情"]
            },
            "paper": {
                "text_length": (200, 2000),
                "sentence_complexity": 0.9,
                "special_symbol_density": 0.1,
                "keywords": ["摘要", "关键词", "实验", "结果", "结论", "参考文献"]
            }
        }
    
    def __init_style_strategies(self):
        """
        初始化文体专属分析策略
        """
        return {
            "news": {
                "segmentation_threshold": 10000,
                "enable_proper_noun_recognition": True,
                "enable_time_recognition": True,
                "postprocessors": [Postprocesser(self.prefix + "ns.dat", "ns", False)]
            },
            "novel": {
                "segmentation_threshold": 8000,
                "enable_proper_noun_recognition": True,
                "enable_time_recognition": False,
                "postprocessors": [Postprocesser(self.prefix + "idiom.dat", "i", False)]
            },
            "weibo": {
                "segmentation_threshold": 5000,
                "enable_emoji_recognition": True,
                "enable_network_slang_recognition": True,
                "postprocessors": []
            },
            "paper": {
                "segmentation_threshold": 12000,
                "enable_technical_term_recognition": True,
                "enable_formula_recognition": True,
                "postprocessors": []
            }
        }
    
    def __detect_style(self, text):
        """
        检测文本的文体类型
        :param text: 输入文本
        :return: 文体类型
        """
        text_length = len(text)
        
        # 计算句子复杂度（简单实现：平均句子长度）
        sentences = re.split(r'[。！？；]', text)
        avg_sentence_length = np.mean([len(sent) for sent in sentences if sent]) if sentences else 0
        sentence_complexity = min(avg_sentence_length / 50, 1.0)
        
        # 计算特殊符号密度
        special_symbols = re.findall(r'[#@<>《》【】()（）\[\]]', text)
        special_symbol_density = len(special_symbols) / len(text) if len(text) > 0 else 0
        
        # 计算关键词匹配度
        style_scores = {}
        for style, features in self.style_features.items():
            score = 0.0
            
            # 文本长度匹配
            if features["text_length"][0] <= text_length <= features["text_length"][1]:
                score += 0.3
            
            # 句子复杂度匹配
            complexity_diff = abs(sentence_complexity - features["sentence_complexity"])
            score += (1 - complexity_diff) * 0.2
            
            # 特殊符号密度匹配
            symbol_diff = abs(special_symbol_density - features["special_symbol_density"])
            score += (1 - symbol_diff) * 0.2
            
            # 关键词匹配
            keyword_count = sum(1 for keyword in features["keywords"] if keyword in text)
            score += (keyword_count / len(features["keywords"])) * 0.3
            
            style_scores[style] = score
        
        # 选择得分最高的文体
        detected_style = max(style_scores, key=style_scores.get)
        
        # 如果得分都很低，返回其他
        if style_scores[detected_style] < 0.5:
            detected_style = "other"
        
        return detected_style
    
    def __detect_mixed_style_boundaries(self, text, window_size=50):
        """
        检测混合文体的边界
        :param text: 输入文本
        :param window_size: 滑动窗口大小
        :return: 文体边界列表
        """
        boundaries = []
        
        for i in range(0, len(text), window_size):
            window_text = text[i:i+window_size]
            if not window_text:
                continue
            
            style = self.__detect_style(window_text)
            boundaries.append({
                "start": i,
                "end": min(i+window_size, len(text)),
                "style": style
            })
        
        return boundaries
    
    def __analyze_with_strategy(self, text, style):
        """
        使用特定文体的分析策略进行分析
        :param text: 输入文本
        :param style: 文体类型
        :return: 分析结果
        """
        if style not in self.style_strategies:
            style = "other"
        
        strategy = self.style_strategies[style]
        
        # 根据策略调整分析器
        if style == "weibo":
            # 微博文体：强化表情和网络流行语识别
            result = self.__analyze_weibo(text)
        elif style == "paper":
            # 论文文体：优化专业术语识别
            result = self.__analyze_paper(text)
        else:
            # 默认使用基础分析器
            result = self.base_analyzer.cut(text, text=False)
        
        # 应用后处理器
        if "postprocessors" in strategy:
            for postprocessor in strategy["postprocessors"]:
                postprocessor.adjustTag(result)
        
        return result
    
    def __analyze_weibo(self, text):
        """
        微博文体分析
        """
        # 识别表情符号
        emoji_pattern = re.compile(r'[\uD800-\uDBFF][\uDC00-\uDFFF]|[:;][-~]?[)D(|P]')
        emojis = emoji_pattern.findall(text)
        
        # 识别@用户和#话题
        at_pattern = re.compile(r'@[^\s]+')
        ats = at_pattern.findall(text)
        
        hash_pattern = re.compile(r'#[^#]+#')
        hashes = hash_pattern.findall(text)
        
        # 使用基础分析器
        result = self.base_analyzer.cut(text, text=False)
        
        # 合并表情、@用户和#话题
        merged_result = []
        i = 0
        while i < len(result):
            word, pos = result[i]
            
            # 检查是否是表情
            if word in emojis:
                merged_result.append((word, "emoji"))
            # 检查是否是@用户
            elif word in ats:
                merged_result.append((word, "at_user"))
            # 检查是否是#话题
            elif word in hashes:
                merged_result.append((word, "hash_topic"))
            else:
                merged_result.append((word, pos))
            
            i += 1
        
        return merged_result
    
    def __analyze_paper(self, text):
        """
        论文文体分析
        """
        # 识别专业术语（简单实现：长词识别）
        technical_term_pattern = re.compile(r'[a-zA-Z0-9]+|[\u4e00-\u9fa5]{4,}')
        technical_terms = technical_term_pattern.findall(text)
        
        # 使用多粒度分析器的细粒度模式
        result = self.granular_analyzer.segment(text, granularity="base")
        
        # 标记专业术语
        marked_result = []
        for item in result:
            if isinstance(item, tuple):
                if len(item) == 3:
                    word, _, pos = item
                else:
                    word, pos = item
            
            if word in technical_terms:
                marked_result.append((word, "technical_term"))
            else:
                marked_result.append((word, pos))
        
        return marked_result
    
    def add_custom_style_rule(self, style, rule):
        """
        添加用户自定义文体规则
        :param style: 文体类型
        :param rule: 规则内容
        """
        self.custom_style_rules.append({
            "style": style,
            "rule": rule
        })
    
    def analyze(self, text, style=None, detect_mixed=False):
        """
        跨文体分析
        :param text: 输入文本
        :param style: 指定文体（可选）
        :param detect_mixed: 是否检测混合文体
        :return: 分析结果
        """
        if detect_mixed:
            # 检测混合文体边界
            boundaries = self.__detect_mixed_style_boundaries(text)
            
            # 对每个边界段使用相应的策略分析
            final_result = []
            for boundary in boundaries:
                segment = text[boundary["start"]:boundary["end"]]
                result = self.__analyze_with_strategy(segment, boundary["style"])
                final_result.extend(result)
            
            return final_result
        else:
            # 使用指定文体或自动检测
            if style is None:
                style = self.__detect_style(text)
            
            return self.__analyze_with_strategy(text, style)
    
    def get_style_distribution(self, text, window_size=50):
        """
        获取文本的文体分布
        :param text: 输入文本
        :param window_size: 滑动窗口大小
        :return: 文体分布
        """
        boundaries = self.__detect_mixed_style_boundaries(text, window_size)
        
        style_counts = collections.defaultdict(int)
        for boundary in boundaries:
            style_counts[boundary["style"]] += 1
        
        total = sum(style_counts.values())
        style_distribution = {style: count/total for style, count in style_counts.items()}
        
        return style_distribution
    
    def update_style_features(self, style, features):
        """
        更新文体特征库
        :param style: 文体类型
        :param features: 新的特征
        """
        if style in self.style_features:
            self.style_features[style].update(features)
        else:
            self.style_features[style] = features
    
    def update_style_strategy(self, style, strategy):
        """
        更新文体分析策略
        :param style: 文体类型
        :param strategy: 新的策略
        """
        if style in self.style_strategies:
            self.style_strategies[style].update(strategy)
        else:
            self.style_strategies[style] = strategy