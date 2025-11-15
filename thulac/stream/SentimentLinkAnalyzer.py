#coding:utf-8
"""
情感倾向与分词联动分析
"""
class SentimentLinkAnalyzer:
    def __init__(self):
        # 情感词库
        self.sentiment_words = {
            "positive": ["好", "优秀", "棒", "满意", "喜欢", "赞", "厉害", "完美"],
            "negative": ["差", "坏", "糟糕", "不满意", "讨厌", "贬", "差", "垃圾"],
            "neutral": ["一般", "普通", "还行", "尚可"]
        }
        
        # 否定词
        self.negation_words = ["不", "没", "无", "非", "否", "未"]
        
        # 情感相关的短语结构
        self.sentiment_phrases = {
            "not_good": ["不", "好"],
            "very_good": ["很", "好"],
            "not_bad": ["不", "差"]
        }
    
    def analyze_sentiment(self, tokens):
        """
        分析情感极性
        """
        sentiment = "neutral"
        score = 0
        has_negation = False
        
        for token in tokens:
            word = token[0]
            
            # 检查否定词
            if word in self.negation_words:
                has_negation = not has_negation
            
            # 检查情感词
            for senti, words in self.sentiment_words.items():
                if word in words:
                    if senti == "positive":
                        score += 1 if not has_negation else -1
                    elif senti == "negative":
                        score += -1 if not has_negation else 1
        
        # 确定情感极性
        if score > 0:
            sentiment = "positive"
        elif score < 0:
            sentiment = "negative"
        
        return sentiment, score
    
    def adjust_segmentation(self, tokens, sentiment_info):
        """
        根据情感信息调整分词结果
        """
        sentiment = sentiment_info[0]
        adjusted_tokens = []
        i = 0
        n = len(tokens)
        
        while i < n:
            word = tokens[i][0]
            pos = tokens[i][2]
            
            # 检查是否需要合并否定词和情感词
            if i < n - 1 and word in self.negation_words:
                next_word = tokens[i+1][0]
                combined = word + next_word
                
                # 检查是否是情感相关短语
                found = False
                for phrase, components in self.sentiment_phrases.items():
                    if [word, next_word] == components:
                        adjusted_tokens.append((combined, "_", "a"))  # 形容词
                        i += 2
                        found = True
                        break
                
                if not found:
                    adjusted_tokens.append(tokens[i])
                    i += 1
            else:
                adjusted_tokens.append(tokens[i])
                i += 1
        
        return adjusted_tokens
    
    def back_correct_segmentation(self, tokens, sentiment_info):
        """
        根据情感分析结果反向修正分词
        """
        sentiment = sentiment_info[0]
        score = sentiment_info[1]
        
        # 示例：如果情感是负面但没有找到否定词，检查是否漏拆了否定结构
        if sentiment == "negative" and score < 0:
            has_negation = any(token[0] in self.negation_words for token in tokens)
            if not has_negation:
                # 简单检查是否有"不得不"等结构
                text = "".join([token[0] for token in tokens])
                if "不得不" in text:
                    # 重新分词
                    corrected_tokens = []
                    i = 0
                    while i < len(text):
                        if text[i:i+3] == "不得不":
                            corrected_tokens.append(("不得不", "_", "d"))  # 副词
                            i += 3
                        else:
                            corrected_tokens.append((text[i], "_", "x"))
                            i += 1
                    return corrected_tokens
        
        return tokens
    
    def process(self, tokens):
        """
        完整的情感-分词联动分析流程
        """
        # 分析情感
        sentiment_info = self.analyze_sentiment(tokens)
        
        # 根据情感调整分词
        adjusted_tokens = self.adjust_segmentation(tokens, sentiment_info)
        
        # 反向修正分词
        corrected_tokens = self.back_correct_segmentation(adjusted_tokens, sentiment_info)
        
        return {
            "tokens": corrected_tokens,
            "sentiment": sentiment_info[0],
            "score": sentiment_info[1],
            "original_tokens": tokens
        }
