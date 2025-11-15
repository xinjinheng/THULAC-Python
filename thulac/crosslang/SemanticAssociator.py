#coding:utf-8
"""
跨语言语义关联分析
构建双语知识图谱，进行同义合并
"""
class SemanticAssociator:
    def __init__(self):
        # 双语知识图谱（简单实现）
        self.bilingual_knowledge = {
            "AI": ["人工智能", "nlp"],
            "Python": ["Python", "编程语言"],
            "NLP": ["自然语言处理"],
            "机器学习": ["machine learning"],
            "深度学习": ["deep learning"],
            "東京": ["东京", "Tokyo"],
            "北京": ["Beijing"]
        }
        
        # 同形异义词映射
        self.homograph_map = {
            "大丈夫": {
                "zh": "大丈夫",
                "ja": "没关系",
                "contexts": {
                    "zh": ["男子汉", "英雄"],
                    "ja": ["没问题", "可以"]
                }
            },
            "手紙": {
                "zh": "手纸",
                "ja": "信",
                "contexts": {
                    "zh": ["卫生", "厕所"],
                    "ja": ["邮件", "发送"]
                }
            }
        }
        
        # 学习参数
        self.learning_rate = 0.1
        self.confidence_threshold = 0.5
        self.dynamic_knowledge = {}  # 动态学习的知识
        self.usage_counts = {}  # 术语使用频率统计
    
    def associate_translations(self, tokens):
        """
        关联跨语言翻译
        """
        associated_results = []
        
        for token in tokens:
            word = token[0]
            pos = token[2]
            
            # 检查是否有双语关联
            if word in self.bilingual_knowledge:
                translations = self.bilingual_knowledge[word]
                associated_results.append({
                    "word": word,
                    "pos": pos,
                    "translations": translations,
                    "type": "crosslang"
                })
            else:
                associated_results.append({
                    "word": word,
                    "pos": pos,
                    "translations": [],
                    "type": "singlelang"
                })
        
        return associated_results
    
    def disambiguate_homograph(self, word, context, languages=None):
        """
        消除同形异义词歧义
        """
        if word not in self.homograph_map:
            return word, "zh"
        
        homograph_info = self.homograph_map[word]
        best_lang = "zh"  # 默认中文
        max_score = 0
        
        # 检查上下文
        for lang, ctx_words in homograph_info["contexts"].items():
            score = 0
            for ctx_word in ctx_words:
                if ctx_word in context:
                    score += 1
            
            if score > max_score:
                max_score = score
                best_lang = lang
        
        return homograph_info[best_lang], best_lang
    
    def merge_synonyms(self, tokens):
        """
        合并同义词
        """
        merged_results = []
        seen_words = set()
        
        for token in tokens:
            word = token[0]
            if word in seen_words:
                continue
            
            seen_words.add(word)
            
            # 检查是否有同义词需要合并
            if word in self.bilingual_knowledge:
                synonyms = self.bilingual_knowledge[word]
                for syn in synonyms:
                    seen_words.add(syn)
            # 检查动态学习的知识
            if word in self.dynamic_knowledge:
                synonyms = self.dynamic_knowledge[word]
                for syn in synonyms:
                    seen_words.add(syn)
            
            merged_results.append(token)
        
        return merged_results
    
    def add_dynamic_association(self, term, translations, confidence=1.0):
        """
        动态添加跨语言关联
        Args:
            term: 源术语
            translations: 翻译列表
            confidence: 置信度 (0-1)
        """
        # 更新动态知识
        if term not in self.dynamic_knowledge:
            self.dynamic_knowledge[term] = []
        
        for trans in translations:
            if trans not in self.dynamic_knowledge[term]:
                self.dynamic_knowledge[term].append(trans)
        
        # 更新使用频率
        if term not in self.usage_counts:
            self.usage_counts[term] = 0
        self.usage_counts[term] += 1
        
        # 如果置信度足够高且使用频率足够，将动态知识合并到静态知识中
        if confidence >= self.confidence_threshold and self.usage_counts[term] >= 5:
            if term not in self.bilingual_knowledge:
                self.bilingual_knowledge[term] = []
            for trans in translations:
                if trans not in self.bilingual_knowledge[term]:
                    self.bilingual_knowledge[term].append(trans)
    
    def learn_from_context(self, tokens, context):
        """
        从上下文学习新的跨语言关联
        Args:
            tokens: 分词结果
            context: 上下文文本
        """
        # 简单的共现学习：如果中英文术语在同一上下文中出现，建立关联
        chinese_terms = [token[0] for token in tokens if token[2] == "zh" and len(token[0]) > 1]
        english_terms = [token[0] for token in tokens if token[2] == "en" and len(token[0]) > 1]
        
        # 学习中英文术语对
        for zh_term in chinese_terms:
            for en_term in english_terms:
                # 简单的共现学习，实际应用中可以加入更复杂的统计方法
                self.add_dynamic_association(zh_term, [en_term], confidence=0.3)
                self.add_dynamic_association(en_term, [zh_term], confidence=0.3)
    
    def associate_translations(self, tokens):
        """
        关联跨语言翻译
        """
        associated_results = []
        
        for token in tokens:
            word = token[0]
            pos = token[2]
            
            # 检查是否有双语关联
            translations = []
            if word in self.bilingual_knowledge:
                translations.extend(self.bilingual_knowledge[word])
            # 检查动态学习的知识
            if word in self.dynamic_knowledge:
                translations.extend(self.dynamic_knowledge[word])
            
            associated_results.append({
                "word": word,
                "pos": pos,
                "translations": translations,
                "type": "crosslang" if translations else "singlelang"
            })
        
        return associated_results
    
    def process(self, tokens, context=None):
        """
        完整的语义关联处理流程
        """
        if context is None:
            context = ""
        
        # 消除同形异义词歧义
        disambiguated_tokens = []
        for token in tokens:
            word = token[0]
            pos = token[2]
            
            disambiguated_word, lang = self.disambiguate_homograph(word, context)
            if disambiguated_word != word:
                disambiguated_tokens.append((disambiguated_word, "_", pos))
            else:
                disambiguated_tokens.append(token)
        
        # 从上下文学习新关联
        self.learn_from_context(disambiguated_tokens, context)
        
        # 关联翻译
        associated = self.associate_translations(disambiguated_tokens)
        
        # 合并同义词
        merged = self.merge_synonyms(disambiguated_tokens)
        
        return {
            "disambiguated": disambiguated_tokens,
            "associated": associated,
            "merged": merged
        }
