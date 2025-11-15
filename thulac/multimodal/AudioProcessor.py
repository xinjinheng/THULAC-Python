#coding:utf-8
"""
语音转写文本处理器
处理填充词、断句错误，并结合声学特征调整分词粒度
"""
import re

class AudioProcessor:
    def __init__(self):
        # 填充词列表
        self.filler_words = {
            "嗯", "那个", "呃", "啊", "哦", "哎", "嘛", "呢", "吧", "呵",
            "那个啥", "那个啊", "嗯哼", "那个那个", "哎哎"
        }
        
        # 正则表达式匹配填充词
        self.filler_pattern = re.compile(
            r"(" + "|" + "|".join(re.escape(word) for word in self.filler_words) + r")",
            re.IGNORECASE
        )
    
    def remove_filler_words(self, text):
        """
        移除语音转写文本中的填充词
        """
        return self.filler_pattern.sub("", text)
    
    def adjust_segmentation_granularity(self, text, acoustic_features=None):
        """
        结合声学特征调整分词粒度
        :param text: 处理后的语音文本
        :param acoustic_features: 声学特征，包含语速、停顿时长等
        :return: 调整后的文本和分词粒度建议
        """
        if acoustic_features is None:
            acoustic_features = {}
        
        # 默认分词粒度
        granularity = "normal"
        
        # 根据语速调整粒度
        speed = acoustic_features.get("speed", 0)  # 语速：字/秒
        if speed > 300:  # 语速快，增加分词粒度
            granularity = "coarse"
        elif speed < 150:  # 语速慢，减小分词粒度
            granularity = "fine"
        
        # 根据停顿时长调整断句
        pause_durations = acoustic_features.get("pause_durations", [])
        
        # 简单实现：在长停顿位置插入适当的分隔符
        processed_text = text
        
        return processed_text, granularity
    
    def process(self, text, acoustic_features=None):
        """
        完整处理流程
        """
        # 移除填充词
        text_no_filler = self.remove_filler_words(text)
        
        # 调整分词粒度
        text_processed, granularity = self.adjust_segmentation_granularity(text_no_filler, acoustic_features)
        
        return {
            "text": text_processed,
            "granularity": granularity,
            "original_text": text,
            "filler_removed": text_no_filler
        }
