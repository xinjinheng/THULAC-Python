#coding:utf-8
"""
热点事件检测器
通过分词结果的词频变化检测热点
"""
import time
from collections import defaultdict

class HotspotDetector:
    def __init__(self, window_size=3600, min_growth_rate=100, min_occurrences=1000):
        self.window_size = window_size  # 时间窗口大小（秒）
        self.min_growth_rate = min_growth_rate  # 最小增长率
        self.min_occurrences = min_occurrences  # 最小出现频次
        
        self.word_counts = defaultdict(lambda: defaultdict(int))  # {time_window: {word: count}}
        self.hotspots = []
    
    def get_time_window(self, timestamp=None):
        """
        获取当前时间窗口
        """
        if timestamp is None:
            timestamp = time.time()
        return int(timestamp // self.window_size)
    
    def update_word_counts(self, tokens, timestamp=None):
        """
        更新词频统计
        """
        time_window = self.get_time_window(timestamp)
        
        for token in tokens:
            word = token[0]
            self.word_counts[time_window][word] += 1
        
        # 清理旧的时间窗口
        current_window = self.get_time_window()
        old_windows = [window for window in self.word_counts if window < current_window - 2]
        for window in old_windows:
            del self.word_counts[window]
    
    def detect_hotspots(self, current_time=None):
        """
        检测热点事件
        """
        current_window = self.get_time_window(current_time)
        previous_window = current_window - 1
        
        if previous_window not in self.word_counts:
            return []
        
        current_counts = self.word_counts[current_window]
        previous_counts = self.word_counts[previous_window]
        
        detected_hotspots = []
        
        for word, current_count in current_counts.items():
            previous_count = previous_counts.get(word, 0)
            
            # 计算增长率
            if previous_count == 0:
                growth_rate = current_count
            else:
                growth_rate = current_count / previous_count
            
            # 检查是否满足热点条件
            if (current_count >= self.min_occurrences and 
                growth_rate >= self.min_growth_rate):
                
                detected_hotspots.append({
                    "word": word,
                    "current_count": current_count,
                    "previous_count": previous_count,
                    "growth_rate": growth_rate,
                    "time_window": current_window,
                    "detected_time": time.time()
                })
        
        # 更新热点列表
        self.hotspots.extend(detected_hotspots)
        
        return detected_hotspots
    
    def generate_hotspot_features(self, hotspots):
        """
        生成热点事件的分词特征库
        """
        hotspot_features = {}
        
        for hotspot in hotspots:
            word = hotspot["word"]
            hotspot_features[word] = {
                "growth_rate": hotspot["growth_rate"],
                "occurrences": hotspot["current_count"],
                "type": "hotspot"
            }
        
        return hotspot_features
    
    def process(self, tokens, timestamp=None):
        """
        完整的热点检测流程
        """
        # 更新词频
        self.update_word_counts(tokens, timestamp)
        
        # 检测热点
        hotspots = self.detect_hotspots(timestamp)
        
        # 生成特征库
        hotspot_features = self.generate_hotspot_features(hotspots)
        
        return {
            "hotspots": hotspots,
            "hotspot_features": hotspot_features
        }
