#coding:utf-8
"""
语言检测模块
识别文本片段的语言类别
"""
import re

class LanguageDetector:
    def __init__(self):
        # 语言特征正则表达式
        self.language_patterns = {
            "zh": re.compile(r"[\u4e00-\u9fa5]+"),  # 中文
            "en": re.compile(r"[a-zA-Z]+"),  # 英文
            "ja": re.compile(r"[\u3040-\u30ff]+"),  # 日文
            "ko": re.compile(r"[\uac00-\ud7af]+"),  # 韩文
            "num": re.compile(r"[0-9]+"),  # 数字
            "punct": re.compile(r"[\p{P}\p{S}]+", re.UNICODE)  # 标点符号
        }
        
        # n-gram语言模型（简单实现）
        self.ngram_model = {
            "zh": {"的": 0.1, "了": 0.05, "是": 0.08},
            "en": {"the": 0.15, "and": 0.1, "of": 0.08},
            "ja": {"の": 0.12, "で": 0.08, "は": 0.07}
        }
    
    def detect_language(self, text):
        """
        检测文本的主要语言
        """
        if not text:
            return "unknown"
        
        # 统计各语言的字符数
        language_counts = {}
        for lang, pattern in self.language_patterns.items():
            matches = pattern.findall(text)
            if matches:
                char_count = sum(len(match) for match in matches)
                language_counts[lang] = char_count
        
        # 选择字符数最多的语言
        if language_counts:
            return max(language_counts, key=language_counts.get)
        
        return "unknown"
    
    def detect_language_segments(self, text):
        """
        检测文本中的语言片段
        :return: 列表，每个元素包含(segment, language)
        改进：处理空格分隔的中英文混合（如 "新冠 COVID-19"）
        """
        # 首先按空格分割文本，保留空格信息
        raw_segments = re.split(r'(\s+)', text)
        
        detected_segments = []
        
        for seg in raw_segments:
            if not seg:  # 空字符串跳过
                continue
                
            if seg.isspace():  # 空格作为单独片段
                detected_segments.append((seg, "space"))
                continue
            
            # 检测当前片段的语言
            seg_lang = self.detect_language(seg)
            
            # 如果片段包含多种语言特征，进一步分割
            if len(seg) > 1:
                # 检查是否包含中文和英文的混合
                has_zh = bool(self.language_patterns["zh"].search(seg))
                has_en = bool(self.language_patterns["en"].search(seg))
                has_num = bool(self.language_patterns["num"].search(seg))
                
                if has_zh and (has_en or has_num):
                    # 分割中文和英文/数字部分
                    parts = []
                    current_part = ""
                    current_part_lang = ""
                    
                    for char in seg:
                        char_lang = "unknown"
                        for lang, pattern in self.language_patterns.items():
                            if pattern.match(char):
                                char_lang = lang
                                break
                        
                        if not current_part:
                            current_part = char
                            current_part_lang = char_lang
                        elif char_lang == current_part_lang:
                            current_part += char
                        elif current_part_lang == "zh" and char_lang in ["en", "num"]:
                            # 中文到英文/数字的切换
                            parts.append((current_part, "zh"))
                            current_part = char
                            current_part_lang = char_lang
                        elif current_part_lang in ["en", "num"] and char_lang == "zh":
                            # 英文/数字到中文的切换
                            parts.append((current_part, "en" if current_part_lang == "en" else "num"))
                            current_part = char
                            current_part_lang = char_lang
                        else:
                            current_part += char
                    
                    if current_part:
                        parts.append((current_part, current_part_lang))
                    
                    detected_segments.extend(parts)
                else:
                    detected_segments.append((seg, seg_lang))
            else:
                detected_segments.append((seg, seg_lang))
        
        # 合并连续相同语言的片段，去除空格片段
        merged_segments = []
        current_segment = ""
        current_lang = ""
        
        for seg, lang in detected_segments:
            if lang == "space":
                # 空格作为分隔符，不影响语言检测
                if current_segment:
                    merged_segments.append((current_segment, current_lang))
                    current_segment = ""
                    current_lang = ""
                continue
            
            if not current_segment:
                current_segment = seg
                current_lang = lang
            elif lang == current_lang:
                current_segment += seg
            else:
                merged_segments.append((current_segment, current_lang))
                current_segment = seg
                current_lang = lang
        
        if current_segment:
            merged_segments.append((current_segment, current_lang))
        
        return merged_segments
    
    def ngram_language_prob(self, text, lang):
        """
        计算文本在指定语言下的概率
        """
        if lang not in self.ngram_model:
            return 0.0
        
        prob = 1.0
        model = self.ngram_model[lang]
        
        # 简单的单字概率
        for char in text:
            if char in model:
                prob *= model[char]
            else:
                prob *= 0.0001  # 未知字符的平滑概率
        
        return prob
