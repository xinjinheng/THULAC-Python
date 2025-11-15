#coding:utf-8
import sys
import os

# 确保能找到thulac模块
sys.path.append(os.path.abspath('.'))

try:
    from thulac import thulac
    print("✓ 成功导入THULAC")
    
    # 初始化分词器
    tl = thulac(seg_only=True)
    print("✓ 成功初始化THULAC")
    
    # 测试基本分词
    text = "中国欢迎你"
    result = tl.cut(text)
    print(f"✓ 基本分词测试成功：{result}")
    
    # 测试跨语言分词器
    from thulac.crosslang import CrossLanguageTokenizer
    clt = CrossLanguageTokenizer(tl)
    print("✓ 成功初始化跨语言分词器")
    
    # 测试跨语言分词
    text = "新冠 COVID-19 疫苗"
    tokens = clt.cut(text)
    print(f"✓ 跨语言分词测试成功：{[(token[0], token[2]) for token in tokens]}")
    
    print("\n✅ 所有测试通过！")
    
except Exception as e:
    print(f"✗ 测试失败：{str(e)}")
    import traceback
    traceback.print_exc()
