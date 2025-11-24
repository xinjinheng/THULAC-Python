# coding:utf-8
import json
import re
import logging
import time
from collections import defaultdict
import pickle
import os

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ErrorPatternManager:
    """管理错误模式库的类"""
    
    def __init__(self, pattern_path=None):
        self.pattern_path = pattern_path
        self.error_patterns = []
        self.pattern_index = defaultdict(list)  # For quick lookup
        self.load_patterns()
    
    def load_patterns(self):
        """从文件加载错误模式"""
        if not self.pattern_path or not os.path.exists(self.pattern_path):
            logger.warning("Error patterns file not found, using default patterns")
            return
        
        try:
            with open(self.pattern_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.error_patterns = data.get('error_patterns', [])
                self._build_pattern_index()
                logger.info(f"Loaded {len(self.error_patterns)} error patterns")
        except Exception as e:
            logger.error(f"Failed to load error patterns: {e}")
    
    def _build_pattern_index(self):
        """构建错误模式索引以提高查询效率"""
        self.pattern_index.clear()
        for pattern in self.error_patterns:
            error_words = pattern.get('error', [])
            for word in error_words:
                self.pattern_index[word].append(pattern)
    
    def add_pattern(self, pattern):
        """添加新的错误模式"""
        if isinstance(pattern, dict):
            self.error_patterns.append(pattern)
            self._build_pattern_index()  # Rebuild index
            logger.info(f"Added new error pattern: {pattern.get('id')}")
            return True
        return False
    
    def remove_pattern(self, pattern_id):
        """移除指定ID的错误模式"""
        original_length = len(self.error_patterns)
        self.error_patterns = [p for p in self.error_patterns if p.get('id') != pattern_id]
        if len(self.error_patterns) != original_length:
            self._build_pattern_index()  # Rebuild index
            logger.info(f"Removed error pattern: {pattern_id}")
            return True
        return False
    
    def find_matching_patterns(self, tokenized_text):
        """查找与分词结果匹配的错误模式"""
        matching_patterns = []
        words = [token[0] for token in tokenized_text] if not isinstance(tokenized_text[0], str) else tokenized_text
        
        # Check all patterns for matches
        for pattern in self.error_patterns:
            error_sequence = pattern.get('error', [])
            pattern_length = len(error_sequence)
            
            # Look for this error sequence in the tokenized text
            for i in range(len(words) - pattern_length + 1):
                if words[i:i+pattern_length] == error_sequence:
                    # Check trigger conditions
                    if self._check_trigger_conditions(pattern, tokenized_text, i):
                        matching_patterns.append({
                            'pattern': pattern,
                            'start_index': i,
                            'end_index': i + pattern_length - 1
                        })
        
        return matching_patterns
    
    def _check_trigger_conditions(self, pattern, tokenized_text, start_index):
        """检查错误模式的触发条件是否满足"""
        conditions = pattern.get('trigger_conditions', [])
        if not conditions:
            return True  # No conditions means always triggered
        
        words = [token[0] for token in tokenized_text] if not isinstance(tokenized_text[0], str) else tokenized_text
        
        for condition in conditions:
            cond_type = condition.get('type')
            
            if cond_type == 'adjacent_words':
                # Check if the specified words are adjacent at the given position
                cond_words = condition.get('words', [])
                if words[start_index:start_index+len(cond_words)] == cond_words:
                    continue
                else:
                    return False
            elif cond_type == 'pos_tag':
                # Check if the tokens have the specified POS tags
                if isinstance(tokenized_text[0], str):
                    continue  # No POS tags available
                cond_pos = condition.get('pos', '')
                if tokenized_text[start_index][1] == cond_pos:
                    continue
                else:
                    return False
            elif cond_type == 'context':
                # Check if the context contains specified words
                context = condition.get('context', [])
                context_window = condition.get('window', 2)
                start = max(0, start_index - context_window)
                end = min(len(words), start_index + len(pattern.get('error', [])) + context_window)
                context_words = words[start:end]
                if all(word in context_words for word in context):
                    continue
                else:
                    return False
            else:
                logger.warning(f"Unknown trigger condition type: {cond_type}")
                return False
        
        return True


class ContextFeatureExtractor:
    """从文本中提取上下文特征的类"""
    
    def __init__(self, config=None):
        self.config = config or {
            'include_pos_tags': True,
            'include_word_length': True,
            'include_semantic_association': False
        }
    
    def extract_features(self, tokenized_text, position):
        """从指定位置提取上下文特征"""
        features = {}
        
        if not tokenized_text:
            return features
        
        # Get the token at the given position
        token = tokenized_text[position]
        word = token[0] if not isinstance(token, str) else token
        
        # Basic features
        features['word'] = word
        features['word_length'] = len(word) if self.config.get('include_word_length') else None
        
        # POS tag feature
        if not isinstance(token, str) and self.config.get('include_pos_tags'):
            features['pos_tag'] = token[1]
        
        # Context features
        window_size = 2
        left_context = tokenized_text[max(0, position - window_size):position]
        right_context = tokenized_text[position + 1:min(len(tokenized_text), position + 1 + window_size)]
        
        features['left_context'] = [t[0] if not isinstance(t, str) else t for t in left_context]
        features['right_context'] = [t[0] if not isinstance(t, str) else t for t in right_context]
        features['left_context_lengths'] = [len(t[0]) if not isinstance(t, str) else len(t) for t in left_context] if self.config.get('include_word_length') else None
        features['right_context_lengths'] = [len(t[0]) if not isinstance(t, str) else len(t) for t in right_context] if self.config.get('include_word_length') else None
        
        # Semantic association features (placeholder)
        if self.config.get('include_semantic_association'):
            features['semantic_similarity'] = self._calculate_semantic_similarity(word, left_context + right_context)
        
        return features
    
    def _calculate_semantic_similarity(self, word, context_words):
        """计算词语与上下文的语义相似度（占位实现）"""
        # This would be implemented with a pre-trained model like Word2Vec or BERT
        # For now, return a dummy value
        return 0.5


class CorrectionDecisionEngine:
    """基于错误模式和上下文特征进行纠错决策的类"""
    
    def __init__(self, config=None):
        self.config = config or {
            'confidence_threshold': 0.7,
            'cache_size': 10000
        }
        self.feature_extractor = ContextFeatureExtractor(config.get('feature_extraction', {}))
        self.error_pattern_manager = ErrorPatternManager(config.get('error_patterns_path'))
        self.correction_cache = {}  # Cache for frequent corrections
        self.model = self._load_model()  # Load pre-trained model if available
    
    def _load_model(self):
        """加载预训练的纠错模型（占位实现）"""
        # This would load a pre-trained classifier (e.g., Naive Bayes)
        # For now, return None and use rule-based correction
        return None
    
    def correct(self, tokenized_text, confidence_threshold=None):
        """对分词结果进行纠错"""
        threshold = confidence_threshold or self.config.get('confidence_threshold', 0.7)
        corrections = []
        
        # Check cache first
        cache_key = tuple((t[0] if not isinstance(t, str) else t) for t in tokenized_text)
        if cache_key in self.correction_cache:
            return self.correction_cache[cache_key]
        
        # Find matching error patterns
        matching_patterns = self.error_pattern_manager.find_matching_patterns(tokenized_text)
        
        # Process each matching pattern
        for match in matching_patterns:
            pattern = match.get('pattern')
            start = match.get('start_index')
            end = match.get('end_index')
            correct_sequence = pattern.get('correct', [])
            confidence = pattern.get('confidence', 0.0)
            
            # If confidence is above threshold, apply correction
            if confidence >= threshold:
                corrections.append({
                    'original': tokenized_text[start:end+1],
                    'corrected': correct_sequence,
                    'start': start,
                    'end': end,
                    'confidence': confidence,
                    'reason': f'Matched error pattern: {pattern.get("id")}'
                })
        
        # Apply corrections (need to handle overlapping patterns)
        corrected_text = self._apply_corrections(tokenized_text, corrections)
        
        # Update cache
        if len(self.correction_cache) < self.config.get('cache_size', 10000):
            self.correction_cache[cache_key] = (corrected_text, corrections)
        
        return corrected_text, corrections
    
    def _apply_corrections(self, tokenized_text, corrections):
        """应用纠错到分词结果，处理重叠情况"""
        if not corrections:
            return tokenized_text.copy()
        
        # Sort corrections by start index and then by length (longer patterns first)
        corrections.sort(key=lambda x: (x['start'], -(x['end'] - x['start'])))
        
        # Apply corrections
        result = []
        last_end = -1
        
        for correction in corrections:
            start = correction['start']
            end = correction['end']
            
            # Add tokens before the correction
            if start > last_end + 1:
                result.extend(tokenized_text[last_end + 1:start])
            
            # Add corrected tokens
            result.extend(correction['corrected'])
            
            last_end = end
        
        # Add remaining tokens
        if last_end < len(tokenized_text) - 1:
            result.extend(tokenized_text[last_end + 1:])
        
        return result


class UserRuleManager:
    """管理用户自定义纠错规则的类"""
    
    def __init__(self):
        self.user_rules = []
    
    def add_rule(self, rule):
        """添加用户自定义规则"""
        if isinstance(rule, dict):
            # Validate rule structure
            if all(k in rule for k in ['id', 'pattern', 'replacement', 'confidence']):
                self.user_rules.append(rule)
                logger.info(f"Added user rule: {rule.get('id')}")
                return True
            else:
                logger.error("Invalid rule format. Missing required fields.")
        return False
    
    def remove_rule(self, rule_id):
        """移除指定ID的用户规则"""
        original_length = len(self.user_rules)
        self.user_rules = [r for r in self.user_rules if r.get('id') != rule_id]
        if len(self.user_rules) != original_length:
            logger.info(f"Removed user rule: {rule_id}")
            return True
        return False
    
    def apply_rules(self, tokenized_text):
        """应用用户自定义规则到分词结果"""
        corrections = []
        is_seg_only = isinstance(tokenized_text[0], str) if tokenized_text else True
        
        # Convert to string with spaces for pattern matching
        if is_seg_only:
            text_str = ' '.join(tokenized_text)
        else:
            text_str = ' '.join([t[0] for t in tokenized_text])
        
        for rule in self.user_rules:
            pattern = rule.get('pattern')
            replacement = rule.get('replacement')
            confidence = rule.get('confidence', 1.0)
            
            # Check if pattern matches
            if re.search(pattern, text_str):
                # Apply string replacement
                corrected_str = re.sub(pattern, replacement, text_str)
                corrected_tokens = corrected_str.split()
                
                # If not seg_only, we need to preserve the original POS tags
                if not is_seg_only and len(corrected_tokens) == len(tokenized_text):
                    corrected_tokens = [(corrected_tokens[i], tokenized_text[i][1], tokenized_text[i][2]) if i < len(tokenized_text) else (corrected_tokens[i], '', '') for i in range(len(corrected_tokens))]
                
                corrections.append({
                    'original': tokenized_text,
                    'corrected': corrected_tokens,
                    'confidence': confidence,
                    'reason': f'Applied user rule: {rule.get("id")}'
                })
                return corrected_tokens, corrections
        
        return tokenized_text, corrections


class CorrectionModule:
    """整合所有纠错功能的主类"""
    
    def __init__(self, config_path=None):
        self.config_path = config_path
        self.config = self.load_config()
        self.correction_enabled = True
        self.correction_strength = self.config.get('default_correction_strength', 'medium')
        self.correction_engine = CorrectionDecisionEngine(self.config)
        self.user_rule_manager = UserRuleManager()
        self.correction_log = []
    
    def load_config(self):
        """加载纠错配置"""
        if not os.path.exists(self.config_path):
            logger.warning(f"Correction config file {self.config_path} not found, using default settings")
            return {
                'error_patterns_path': 'thulac/correction/error_patterns.json',
                'default_correction_strength': 'medium',
                'confidence_threshold': 0.7,
                'feature_extraction': {
                    'include_pos_tags': True,
                    'include_word_length': True,
                    'include_semantic_association': False
                },
                'log_level': 'INFO',
                'cache_size': 10000,
                'batch_size': 1000
            }
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load correction config: {e}")
            return {}
    
    def enable_correction(self, strength='medium'):
        """开启纠错功能"""
        self.correction_enabled = True
        self.correction_strength = strength
        # Set confidence threshold based on strength
        if strength == 'low':
            self.correction_engine.config['confidence_threshold'] = 0.9
        elif strength == 'medium':
            self.correction_engine.config['confidence_threshold'] = 0.7
        elif strength == 'high':
            self.correction_engine.config['confidence_threshold'] = 0.5
        logger.info(f"Correction enabled with strength: {strength}")
    
    def disable_correction(self):
        """关闭纠错功能"""
        self.correction_enabled = False
        logger.info("Correction disabled")
    
    def add_correction_rule(self, rule):
        """添加自定义纠错规则"""
        return self.user_rule_manager.add_rule(rule)
    
    def correct_tokenized_text(self, tokenized_text):
        """对分词结果进行纠错"""
        if not self.correction_enabled:
            return tokenized_text, []
        
        # Apply user rules first
        corrected, user_corrections = self.user_rule_manager.apply_rules(tokenized_text)
        
        # Apply pattern-based correction
        final_corrected, pattern_corrections = self.correction_engine.correct(corrected)
        
        # Combine corrections
        all_corrections = user_corrections + pattern_corrections
        
        # Log corrections
        if all_corrections:
            self.correction_log.append({
                'original': tokenized_text,
                'corrected': final_corrected,
                'corrections': all_corrections,
                'timestamp': time.time()
            })
        
        return final_corrected, all_corrections
    
    def get_correction_log(self):
        """获取纠错日志"""
        return self.correction_log
    
    def clear_correction_log(self):
        """清除纠错日志"""
        self.correction_log = []
        logger.info("Correction log cleared")