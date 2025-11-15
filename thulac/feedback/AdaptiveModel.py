#coding:utf-8
"""
自适应分词模型
根据用户反馈动态优化分词规则
"""
class AdaptiveModel:
    def __init__(self, base_model):
        self.base_model = base_model
        self.user_rules = []
        self.domain_rules = []
        self.personalized_rules = {}
    
    def add_user_rule(self, rule):
        """
        添加用户规则
        """
        self.user_rules.append(rule)
    
    def add_domain_rule(self, domain, rule):
        """
        添加领域规则
        """
        if domain not in self.domain_rules:
            self.domain_rules[domain] = []
        self.domain_rules[domain].append(rule)
    
    def add_personalized_rule(self, user_id, rule):
        """
        添加个性化规则
        """
        if user_id not in self.personalized_rules:
            self.personalized_rules[user_id] = []
        self.personalized_rules[user_id].append(rule)
    
    def apply_adaptive_rules(self, text, user_id=None, domain=None):
        """
        应用自适应规则
        """
        processed_text = text
        
        # 应用基础模型
        base_result = self.base_model.cut(text)
        
        # 应用所有规则
        all_rules = []
        all_rules.extend(self.user_rules)
        if domain and domain in self.domain_rules:
            all_rules.extend(self.domain_rules[domain])
        if user_id and user_id in self.personalized_rules:
            all_rules.extend(self.personalized_rules[user_id])
        
        # 按优先级排序规则
        all_rules.sort(key=lambda x: x.get("priority", 0), reverse=True)
        
        # 应用规则
        for rule in all_rules:
            base_result = self._apply_rule(base_result, rule)
        
        return base_result
    
    def _apply_rule(self, result, rule):
        """
        应用单个规则
        """
        rule_type = rule.get("type", "")
        pattern = rule.get("pattern", "")
        action = rule.get("action", "")
        context_pattern = rule.get("context_pattern", {})
        
        if rule_type == "word_boundary":
            return self._adjust_word_boundary(result, pattern, action, context_pattern)
        elif rule_type == "pos_correction":
            return self._correct_pos(result, pattern, action)
        elif rule_type == "new_words":
            return self._add_new_word(result, pattern, action)
        
        return result
    
    def _adjust_word_boundary(self, result, pattern, action, context_pattern):
        """
        调整词边界
        """
        if action != "merge":
            return result
        
        text = "".join([word[0] for word in result])
        if pattern not in text:
            return result
        
        new_result = []
        i = 0
        n = len(result)
        pattern_len = len(pattern)
        
        while i < n:
            # 检查是否匹配pattern
            if i + pattern_len <= n:
                candidate = "".join([word[0] for word in result[i:i+pattern_len]])
                if candidate == pattern:
                    # 检查上下文条件
                    context_match = True
                    left_context = ""
                    right_context = ""
                    
                    # 收集左侧上下文
                    left_context_len = context_pattern.get("left_len", 1)
                    if i > 0:
                        left_start = max(0, i - left_context_len)
                        left_context = "".join([word[0] for word in result[left_start:i]])
                    
                    # 收集右侧上下文
                    right_context_len = context_pattern.get("right_len", 1)
                    if i + pattern_len < n:
                        right_end = min(n, i + pattern_len + right_context_len)
                        right_context = "".join([word[0] for word in result[i+pattern_len:right_end]])
                    
                    # 检查上下文模式
                    if "left" in context_pattern:
                        if not left_context.endswith(context_pattern["left"]):
                            context_match = False
                    if "right" in context_pattern:
                        if not right_context.startswith(context_pattern["right"]):
                            context_match = False
                    if "exclude_left" in context_pattern:
                        if left_context.endswith(context_pattern["exclude_left"]):
                            context_match = False
                    if "exclude_right" in context_pattern:
                        if right_context.startswith(context_pattern["exclude_right"]):
                            context_match = False
                    
                    # 如果上下文匹配，应用规则
                    if context_match:
                        new_result.append((pattern, "_", "uw"))
                        i += pattern_len
                        continue
            
            # 不匹配或上下文不满足，保留原词
            new_result.append(result[i])
            i += 1
        
        return result
    
    def _correct_pos(self, result, pattern, action):
        """
        修正词性
        """
        new_result = []
        for word in result:
            if word[0] == pattern:
                new_result.append((word[0], "_", action))
            else:
                new_result.append(word)
        return new_result
    
    def _add_new_word(self, result, pattern, action):
        """
        添加新词
        """
        # 简单实现：在结果中添加新词
        if pattern not in [word[0] for word in result]:
            result.append((pattern, "_", action))
        return result
