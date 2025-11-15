# 上下文感知反馈处理系统优化方案

## 问题分析

用户反馈处理模块存在以下问题：
1. **简单字符串匹配**：_apply_rule方法仅通过简单的字符串匹配实现词边界调整，未考虑上下文语义对分词边界的影响
2. **上下文缺失**：UserKnowledgeBase未充分利用反馈的上下文信息，导致自适应规则无法区分不同语境下的分词边界
3. **优先级缺失**：规则应用顺序不明确，缺乏基于反馈频率的优先级机制

## 解决方案

### 1. 上下文感知规则设计

#### 核心思路
- 规则中添加上下文模式字段，支持左右上下文匹配
- 实现上下文排除机制，用于区分不同语境
- 基于反馈频率设置规则优先级

#### 规则结构
```python
{
    "type": "word_boundary",
    "pattern": "机器学习",
    "action": "merge",
    "context_pattern": {
        "right": "模型",       # 右侧上下文为"模型"时匹配
        "right_len": 1,        # 右侧上下文长度为1
        "exclude_left": "/",   # 左侧上下文为"/"时排除
        "priority": 15         # 规则优先级
    }
}
```

### 2. 核心模块优化

#### (1) UserKnowledgeBase.py
- 修复时间模块导入问题
- 完善反馈条目验证
- 支持完整的上下文信息存储

#### (2) FeedbackProcessor.py
- 添加从知识库生成自适应规则的功能
- 实现规则优先级排序（基于反馈次数）
- 支持上下文特征提取

#### (3) AdaptiveModel.py
- 优化_apply_rule方法，添加上下文匹配逻辑
- 实现_adjust_word_boundary的上下文感知合并
- 支持规则优先级应用

### 3. 上下文匹配逻辑

#### 上下文收集
- 左侧上下文：默认收集1个词
- 右侧上下文：默认收集1个词
- 支持通过left_len/right_len参数调整上下文长度

#### 上下文匹配
- 精确匹配：完全匹配上下文内容
- 排除匹配：排除特定上下文
- 条件组合：支持多种上下文条件组合

#### 匹配优先级
1. 精确上下文匹配规则
2. 上下文排除规则
3. 普通规则

## 使用示例

### 1. 基础使用
```python
from thulac import thulac
from thulac.feedback.FeedbackProcessor import FeedbackProcessor
from thulac.feedback.AdaptiveModel import AdaptiveModel

# 初始化模型
base_model = thulac(seg_only=True)
processor = FeedbackProcessor()
adaptive_model = AdaptiveModel(base_model)

# 添加上下文反馈
feedback = {
    "type": "word_boundary",
    "content": {"phrase": "机器学习"},
    "context": {"right": "模型"},  # 仅在右侧为"模型"时合并
    "user_id": "user1"
}

processor.process_feedback(feedback)

# 生成并应用规则
rules = processor.generate_adaptive_rules()
for rule in rules:
    adaptive_model.add_user_rule(rule)

# 测试分词
result = adaptive_model.apply_adaptive_rules("机器学习模型")  # ["机器学习", "模型"]
result = adaptive_model.apply_adaptive_rules("机器 / 学习能力")  # ["机器", "学习", "能力"]
```

### 2. 复杂上下文场景

#### 场景1："机器学习模型"
规则：`{"pattern":"机器学习", "right":"模型"}`
结果：合并为"机器学习"

#### 场景2："机器 / 学习能力"
规则：`{"pattern":"机器学习", "exclude_right":"能力"}`
结果：不合并，保持"机器 / 学习 / 能力"

#### 场景3："人工智能和机器学习"
规则：无特定上下文
结果：根据基础模型分词

## 性能优化

### 1. 规则优化
- 按优先级排序规则
- 高频规则优先应用
- 上下文匹配缓存

### 2. 上下文提取
- 固定长度上下文提取（默认1-2词）
- 避免过宽上下文匹配

### 3. 规则应用
- 单次扫描结果列表
- 避免嵌套循环

## 未来扩展

### 1. 上下文自动学习
- 基于统计方法自动发现上下文规律
- 无需手动指定上下文条件

### 2. 多粒度上下文
- 支持字符级、词级、短语级上下文
- 结合领域知识的上下文扩展

### 3. 自适应阈值调整
- 根据反馈频率自动调整规则优先级
- 动态更新规则应用策略

## 总结

通过以上优化，我们实现了上下文感知的反馈处理系统，解决了"机器学习"在不同语境下的分词边界问题。系统具备以下特点：

1. **上下文感知**：基于左右上下文条件区分不同语境
2. **优先级机制**：高频反馈规则优先应用
3. **灵活配置**：支持多种上下文匹配条件
4. **兼容性**：与原系统完全兼容

该系统能够显著提高分词精度，特别是在复杂语境下的词边界处理。