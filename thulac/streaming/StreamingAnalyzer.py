#coding:utf-8
"""
支持流式增量文本的实时词法分析引擎
基于滑动窗口的流式处理架构
"""

from ..character.CBTaggingDecoder import CBTaggingDecoder
from ..base.Dat import Dat
from ..manage.Postprocesser import Postprocesser
import collections
import time

class StreamingAnalyzer:
    def __init__(self, model_path=None, window_size=100, cache_size=500, decay_rate=0.9):
        """
        初始化流式分析器
        :param model_path: 模型路径
        :param window_size: 滑动窗口大小
        :param cache_size: 上下文缓存大小
        :param decay_rate: 词频衰减率
        """
        self.model_path = model_path
        self.window_size = window_size
        self.cache_size = cache_size
        self.decay_rate = decay_rate
        
        self.prefix = self.__set_prefix()
        
        # 初始化分词器
        self.analyzer = CBTaggingDecoder()
        self.analyzer.init(self.prefix + "model_c_model.bin", 
                          self.prefix + "model_c_dat.bin", 
                          self.prefix + "model_c_label.txt")
        self.analyzer.threshold = 10000
        
        # 动态上下文缓存池
        self.context_cache = collections.deque(maxlen=cache_size)
        
        # 增量词典（词频字典）
        self.incremental_dict = collections.defaultdict(lambda: {
            'count': 0,
            'last_seen': time.time(),
            'tag': 'uw'  # 默认用户词
        })
        
        # 滑动窗口缓冲区
        self.window_buffer = ""
        
        # 结果缓冲区
        self.result_buffer = []
    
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
    
    def process(self, input_text):
        """
        处理增量输入文本
        :param input_text: 增量输入文本
        :return: 实时分析结果
        """
        # 将输入文本添加到窗口缓冲区
        self.window_buffer += input_text
        
        results = []
        
        # 当窗口缓冲区超过窗口大小时，处理窗口内容
        while len(self.window_buffer) >= self.window_size:
            # 取出窗口内容
            window_text = self.window_buffer[:self.window_size]
            
            # 结合上下文缓存进行分析
            context_enhanced_text = self.__enhance_with_context(window_text)
            
            # 分词
            tokens = self.__segment_with_context(context_enhanced_text)
            
            # 处理跨窗口一致性
            tokens = self.__handle_cross_window_consistency(tokens)
            
            # 更新上下文缓存
            self.__update_context_cache(tokens)
            
            # 更新结果缓冲区
            self.result_buffer.extend(tokens)
            
            # 移除已处理的内容
            self.window_buffer = self.window_buffer[self.window_size:]
            
            # 返回部分结果
            if len(self.result_buffer) > self.window_size:
                results.extend(self.result_buffer[:self.window_size])
                self.result_buffer = self.result_buffer[self.window_size:]
        
        return results
    
    def __enhance_with_context(self, text):
        """结合上下文缓存增强当前窗口文本"""
        if not self.context_cache:
            return text
        
        # 取最近的几个上下文词
        recent_context = list(self.context_cache)[-5:]  # 取最近5个上下文
        context_str = "".join([word for word, _, _ in recent_context])
        
        # 上下文增强（简单示例：将上下文与当前文本拼接）
        # 实际应更智能地结合上下文信息
        return context_str + text
    
    def __segment_with_context(self, text):
        """结合上下文进行分词"""
        self.analyzer.sequence = text
        self.analyzer.len = len(text)
        self.analyzer.dp()
        
        result = self.analyzer.result
        
        # 应用增量词典
        if self.incremental_dict:
            # 简单的增量词典应用
            # 实际应实现更高效的词典匹配
            i = 0
            while i < len(result):
                tmp = result[i][0]
                for j in range(i+1, min(i+5, len(result))):  # 最多匹配5个词
                    tmp += result[j][0]
                    if tmp in self.incremental_dict:
                        # 合并词语
                        result[i] = (tmp, '_', self.incremental_dict[tmp]['tag'])
                        del result[i+1:j+1]
                        break
                i += 1
        
        return result
    
    def __handle_cross_window_consistency(self, tokens):
        """处理跨窗口一致性"""
        if not tokens or not self.context_cache:
            return tokens
        
        # 检查是否有跨窗口的复合词
        last_context_word = self.context_cache[-1][0]
        first_window_word = tokens[0][0]
        
        combined_word = last_context_word + first_window_word
        
        # 检查是否在词典中或有足够的词频
        if combined_word in self.incremental_dict and self.incremental_dict[combined_word]['count'] > 2:
            # 更新上下文缓存中的最后一个词
            self.context_cache[-1] = (combined_word, '_', self.incremental_dict[combined_word]['tag'])
            # 移除窗口中的第一个词
            tokens = tokens[1:]
        
        return tokens
    
    def __update_context_cache(self, tokens):
        """更新上下文缓存"""
        for token in tokens:
            self.context_cache.append(token)
    
    def add_new_word(self, word, tag='uw', count=1):
        """
        实时添加新词
        :param word: 新词
        :param tag: 词性
        :param count: 初始词频
        """
        self.incremental_dict[word] = {
            'count': count,
            'last_seen': time.time(),
            'tag': tag
        }
    
    def update_word_frequency(self):
        """更新词频（衰减低频词）"""
        current_time = time.time()
        
        # 衰减词频
        for word, info in list(self.incremental_dict.items()):
            # 根据时间衰减词频
            time_diff = current_time - info['last_seen']
            decay_factor = self.decay_rate ** (time_diff / 3600)  # 每小时衰减一次
            info['count'] *= decay_factor
            info['last_seen'] = current_time
            
            # 移除低频词
            if info['count'] < 0.5:
                del self.incremental_dict[word]
    
    def flush(self):
        """处理剩余的缓冲内容"""
        if self.window_buffer:
            # 处理剩余内容
            context_enhanced_text = self.__enhance_with_context(self.window_buffer)
            tokens = self.__segment_with_context(context_enhanced_text)
            tokens = self.__handle_cross_window_consistency(tokens)
            self.__update_context_cache(tokens)
            self.result_buffer.extend(tokens)
            self.window_buffer = ""
        
        # 返回所有结果
        results = self.result_buffer.copy()
        self.result_buffer = []
        return results
    
    def get_context_cache(self):
        """获取当前上下文缓存"""
        return list(self.context_cache)
    
    def get_incremental_dict(self):
        """获取当前增量词典"""
        return dict(self.incremental_dict)