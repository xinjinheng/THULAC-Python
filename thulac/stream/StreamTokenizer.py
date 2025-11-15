#coding:utf-8
"""
实时流式分词器
处理大规模文本流
"""
class StreamTokenizer:
    def __init__(self, base_tokenizer, batch_size=1000):
        self.base_tokenizer = base_tokenizer
        self.batch_size = batch_size
        self.context_cache = {}  # 上下文缓存
    
    def incremental_segment(self, text):
        """
        增量分词
        """
        # 简单实现：按段落分割
        paragraphs = text.split("\n")
        results = []
        
        for para in paragraphs:
            if not para:
                continue
            
            # 调用基础分词器
            tokens = self.base_tokenizer.cut(para)
            
            # 更新上下文缓存
            for token in tokens:
                word = token[0]
                pos = token[2]
                if word not in self.context_cache:
                    self.context_cache[word] = pos
            
            results.extend(tokens)
        
        return results
    
    def batch_process(self, text_stream):
        """
        批量处理文本流
        """
        batch = []
        batch_results = []
        
        for text in text_stream:
            batch.append(text)
            
            if len(batch) >= self.batch_size:
                # 批量处理
                for t in batch:
                    tokens = self.incremental_segment(t)
                    batch_results.extend(tokens)
                batch = []
        
        # 处理剩余批次
        if batch:
            for t in batch:
                tokens = self.incremental_segment(t)
                batch_results.extend(tokens)
        
        return batch_results
    
    def get_contextual_pos(self, word):
        """
        获取上下文词性
        """
        return self.context_cache.get(word, None)
    
    def clear_context(self):
        """
        清除上下文缓存
        """
        self.context_cache.clear()
