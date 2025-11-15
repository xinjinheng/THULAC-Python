#coding:utf-8
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from thulac import thulac

def test_crosslang_tokenization():
    """
    测试跨语言分词功能
    """
    print("=" * 50)
    print("测试跨语言分词功能")
    print("=" * 50)
    
    # 初始化THULAC
    tl = thulac(seg_only=True)
    
    # 测试用例
    test_cases = [
        "新冠COVID-19疫苗研发进展",
        "人工智能AI改变世界",
        "Python是一种流行的编程语言",
        "東京Tokyo是日本的首都",
        "手紙在日语中是信的意思",
        "大丈夫在中文和日语中有不同的含义"
    ]
    
    for text in test_cases:
        print(f"\n原文本：{text}")
        
        # 使用跨语言分词
        tokens = tl.crosslang_tokenizer.cut(text)
        print(f"分词结果：{[(token[0], token[2]) for token in tokens]}")
        
        # 使用语义关联分析
        associated = tl.crosslang_tokenizer.semantic_associator.process(tokens, text)
        print(f"语义关联：{[{"word": item["word"], "translations": item["translations"]} for item in associated["associated"]]}")

def test_dynamic_learning():
    """
    测试动态学习功能
    """
    print("\n" + "=" * 50)
    print("测试动态学习功能")
    print("=" * 50)
    
    tl = thulac(seg_only=True)
    
    # 初始测试：处理未学习的术语
    print("\n1. 初始测试（未学习新术语）：")
    text1 = "我们正在研究mRNA疫苗"
    tokens1 = tl.crosslang_tokenizer.cut(text1)
    print(f"原文本：{text1}")
    print(f"分词结果：{[(token[0], token[2]) for token in tokens1]}")
    associated1 = tl.crosslang_tokenizer.semantic_associator.process(tokens1, text1)
    print(f"语义关联：{[{"word": item["word"], "translations": item["translations"]} for item in associated1["associated"]]}")
    
    # 手动添加动态关联
    print("\n2. 手动添加动态关联：")
    tl.crosslang_tokenizer.semantic_associator.add_dynamic_association("mRNA", ["信使核糖核酸"], confidence=0.8)
    tl.crosslang_tokenizer.semantic_associator.add_dynamic_association("疫苗", ["vaccine"], confidence=0.9)
    
    # 再次测试
    tokens2 = tl.crosslang_tokenizer.cut(text1)
    associated2 = tl.crosslang_tokenizer.semantic_associator.process(tokens2, text1)
    print(f"分词结果：{[(token[0], token[2]) for token in tokens2]}")
    print(f"语义关联：{[{"word": item["word"], "translations": item["translations"]} for item in associated2["associated"]]}")
    
    # 测试上下文学习
    print("\n3. 上下文学习测试：")
    text3 = "人工智能AI和机器学习ML是当前的研究热点"
    tokens3 = tl.crosslang_tokenizer.cut(text3)
    print(f"原文本：{text3}")
    print(f"分词结果：{[(token[0], token[2]) for token in tokens3]}")
    
    # 处理多次以积累学习
    for i in range(3):
        associated3 = tl.crosslang_tokenizer.semantic_associator.process(tokens3, text3)
    
    print(f"学习后的语义关联：{[{"word": item["word"], "translations": item["translations"]} for item in associated3["associated"]]}")

def test_special_cases():
    """
    测试特殊情况处理
    """
    print("\n" + "=" * 50)
    print("测试特殊情况处理")
    print("=" * 50)
    
    tl = thulac(seg_only=True)
    
    # 测试中英文紧密结合的情况
    text = "COVID-19疫苗mRNA技术"
    print(f"\n原文本：{text}")
    tokens = tl.crosslang_tokenizer.cut(text)
    print(f"分词结果：{[(token[0], token[2]) for token in tokens]}")
    associated = tl.crosslang_tokenizer.semantic_associator.process(tokens, text)
    print(f"语义关联：{[{"word": item["word"], "translations": item["translations"]} for item in associated["associated"]]}")
    
    # 测试同形异义词
    text = "手紙を出す"
    print(f"\n原文本：{text}")
    tokens = tl.crosslang_tokenizer.cut(text)
    print(f"分词结果：{[(token[0], token[2]) for token in tokens]}")
    associated = tl.crosslang_tokenizer.semantic_associator.process(tokens, text)
    print(f"语义关联：{[{"word": item["word"], "translations": item["translations"]} for item in associated["associated"]]}")

if __name__ == "__main__":
    test_crosslang_tokenization()
    test_dynamic_learning()
    test_special_cases()
    print("\n" + "=" * 50)
    print("所有测试完成")
    print("=" * 50)
