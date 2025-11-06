#coding:utf-8
"""
词法分析与错误诊断的闭环反馈系统
实现"分析-诊断-纠错-优化"的闭环
"""

from .. import thulac as thulac_base
from ..multi_granularity.MultiGranularityAnalyzer import MultiGranularityAnalyzer
import difflib
import collections
import re

class ErrorDiagnosisSystem:
    def __init__(self, model_path=None):
        """
        初始化错误诊断系统
        :param model_path: 模型路径
        """
        self.model_path = model_path
        
        # 初始化多个分析模型
        self.models = {
            "thulac_base": thulac_base(model_path=model_path),
            "thulac_granular": MultiGranularityAnalyzer(model_path=model_path)
        }
        
        # 错误类型定义
        self.error_types = {
            "boundary_error": "分词边界错误",
            "pos_error": "词性标注错误",
            "unknown_word_error": "未登录词错误",
            "other_error": "其他错误"
        }
        
        # 纠错历史数据库
        self.correction_history = []
        
        # 错误模式库
        self.error_patterns = collections.defaultdict(int)
        
        # 动态优化规则
        self.optimization_rules = []
    
    def analyze_with_multiple_models(self, text):
        """
        使用多个模型进行分析
        :param text: 输入文本
        :return: 多个模型的分析结果
        """
        results = {}
        
        for model_name, model in self.models.items():
            if model_name == "thulac_base":
                # 使用基础THULAC模型
                result = model.cut(text, text=False)
            else:
                # 使用多粒度模型
                result = model.segment(text)
            
            results[model_name] = result
        
        return results
    
    def diagnose_errors(self, text, model_results):
        """
        诊断分析结果中的错误
        :param text: 输入文本
        :param model_results: 多个模型的分析结果
        :return: 错误诊断结果
        """
        errors = []
        
        # 转换为统一格式以便比较
        formatted_results = []
        for model_name, result in model_results.items():
            formatted = []
            for item in result:
                if isinstance(item, tuple):
                    if len(item) == 2:
                        word, pos = item
                    else:
                        word, _, pos = item
                    formatted.append((word, pos))
            formatted_results.append((model_name, formatted))
        
        # 比较不同模型的结果
        if len(formatted_results) < 2:
            return errors  # 至少需要两个模型结果进行比较
        
        # 以第一个模型结果为基准
        base_model, base_result = formatted_results[0]
        
        for i in range(1, len(formatted_results)):
            comp_model, comp_result = formatted_results[i]
            
            # 比较分词边界
            base_words = [word for word, _ in base_result]
            comp_words = [word for word, _ in comp_result]
            
            if base_words != comp_words:
                # 分词边界不一致
                error = {
                    "error_type": "boundary_error",
                    "text": text,
                    "base_result": base_result,
                    "comparison_result": comp_result,
                    "confidence": 0.8,  # 简单的置信度计算
                    "position": self.__find_error_position(base_words, comp_words)
                }
                errors.append(error)
            
            # 比较词性标注
            for j in range(min(len(base_result), len(comp_result))):
                base_word, base_pos = base_result[j]
                comp_word, comp_pos = comp_result[j]
                
                if base_word == comp_word and base_pos != comp_pos:
                    # 词性标注不一致
                    error = {
                        "error_type": "pos_error",
                        "text": text,
                        "word": base_word,
                        "base_pos": base_pos,
                        "comp_pos": comp_pos,
                        "confidence": 0.9,
                        "position": j
                    }
                    errors.append(error)
        
        # 检测未登录词
        self.__detect_unknown_words(text, base_result, errors)
        
        return errors
    
    def __find_error_position(self, base_words, comp_words):
        """找到错误位置"""
        # 使用difflib找到差异位置
        s = difflib.SequenceMatcher(None, base_words, comp_words)
        for tag, i1, i2, j1, j2 in s.get_opcodes():
            if tag != 'equal':
                return {
                    "base_start": i1,
                    "base_end": i2,
                    "comp_start": j1,
                    "comp_end": j2
                }
        return None
    
    def __detect_unknown_words(self, text, result, errors):
        """检测未登录词"""
        # 简单的未登录词检测：长度超过一定阈值或包含特殊字符
        for i, (word, pos) in enumerate(result):
            if len(word) > 4 or re.search(r"[^\u4e00-\u9fa5a-zA-Z0-9]", word):
                # 可能是未登录词
                error = {
                    "error_type": "unknown_word_error",
                    "text": text,
                    "word": word,
                    "pos": pos,
                    "confidence": 0.7,
                    "position": i
                }
                errors.append(error)
    
    def add_correction(self, original_text, error_type, correction, confidence=1.0):
        """
        添加纠错记录
        :param original_text: 原始文本
        :param error_type: 错误类型
        :param correction: 纠错结果
        :param confidence: 置信度
        """
        correction_record = {
            "timestamp": time.time(),
            "original_text": original_text,
            "error_type": error_type,
            "correction": correction,
            "confidence": confidence
        }
        
        self.correction_history.append(correction_record)
        
        # 更新错误模式库
        self.__update_error_patterns(correction_record)
        
        # 生成优化规则
        self.__generate_optimization_rules(correction_record)
    
    def __update_error_patterns(self, correction_record):
        """
        更新错误模式库
        :param correction_record: 纠错记录
        """
        original_text = correction_record["original_text"]
        error_type = correction_record["error_type"]
        correction = correction_record["correction"]
        
        # 简单的模式提取：错误类型 + 原始文本片段
        pattern = f"{error_type}:{original_text[:20]}"  # 取前20个字符作为模式
        self.error_patterns[pattern] += 1
    
    def __generate_optimization_rules(self, correction_record):
        """
        生成优化规则
        :param correction_record: 纠错记录
        """
        original_text = correction_record["original_text"]
        error_type = correction_record["error_type"]
        correction = correction_record["correction"]
        
        # 简单的规则生成示例
        if error_type == "boundary_error":
            # 提取正确的分词边界
            correct_words = [word for word, _ in correction]
            rule = {
                "type": "boundary_fix",
                "pattern": original_text,
                "correction": correct_words,
                "confidence": correction_record["confidence"]
            }
            self.optimization_rules.append(rule)
        
        elif error_type == "pos_error":
            # 提取正确的词性标注
            for word, pos in correction:
                rule = {
                    "type": "pos_fix",
                    "word": word,
                    "correct_pos": pos,
                    "confidence": correction_record["confidence"]
                }
                self.optimization_rules.append(rule)
    
    def apply_optimization_rules(self, text, result):
        """
        应用优化规则
        :param text: 输入文本
        :param result: 初始分析结果
        :return: 优化后的分析结果
        """
        optimized_result = result.copy()
        
        for rule in self.optimization_rules:
            if rule["type"] == "boundary_fix":
                # 应用边界修复规则
                if rule["pattern"] in text:
                    optimized_result = rule["correction"]
                    break
            
            elif rule["type"] == "pos_fix":
                # 应用词性修复规则
                for i, (word, pos) in enumerate(optimized_result):
                    if word == rule["word"]:
                        optimized_result[i] = (word, rule["correct_pos"])
        
        return optimized_result
    
    def get_error_patterns(self, top_n=10):
        """
        获取高频错误模式
        :param top_n: 前N个模式
        :return: 高频错误模式
        """
        sorted_patterns = sorted(self.error_patterns.items(), key=lambda x: x[1], reverse=True)
        return sorted_patterns[:top_n]
    
    def get_correction_history(self):
        """
        获取纠错历史
        :return: 纠错历史记录
        """
        return self.correction_history
    
    def run_closed_loop(self, text):
        """
        运行闭环反馈系统
        :param text: 输入文本
        :return: 最终分析结果
        """
        # 1. 多模型分析
        model_results = self.analyze_with_multiple_models(text)
        
        # 2. 错误诊断
        errors = self.diagnose_errors(text, model_results)
        
        # 3. 应用优化规则（如果有）
        base_result = model_results[list(model_results.keys())[0]]
        optimized_result = self.apply_optimization_rules(text, base_result)
        
        # 4. 返回结果
        return {
            "original_text": text,
            "model_results": model_results,
            "errors": errors,
            "optimized_result": optimized_result
        }