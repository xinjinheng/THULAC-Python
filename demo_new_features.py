#coding:utf-8
"""
THULAC-Python新功能演示
展示多粒度分词、对抗学习适配、流式分析、错误诊断和跨文体分析
"""

import sys
import os

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from thulac.multi_granularity.MultiGranularityAnalyzer import MultiGranularityAnalyzer
from thulac.adversarial.AdversarialAdapter import AdversarialAdapter
from thulac.streaming.StreamingAnalyzer import StreamingAnalyzer
from thulac.diagnosis.ErrorDiagnosisSystem import ErrorDiagnosisSystem
from thulac.style.StyleAdaptiveAnalyzer import StyleAdaptiveAnalyzer

def demo_multi_granularity():
    """
    演示多粒度词法分析与语义角色联动系统
    """
    print("=" * 60)
    print("演示1：多粒度词法分析与语义角色联动系统")
    print("=" * 60)
    
    # 初始化多粒度分析器
    analyzer = MultiGranularityAnalyzer()
    
    text = "我爱自然语言处理技术"
    
    # 不同粒度分词
    print(f"输入文本：{text}")
    print()
    
    for granularity in ["base", "compound", "collocation"]:
        result = analyzer.segment(text, granularity=granularity, with_semantic=True)
        print(f"{granularity}粒度：")
        for word, pos, roles in result:
            print(f"  {word}/{pos} [{','.join(roles)}]")
    
    # 自动粒度切换
    print()
    print("自动粒度切换：")
    complex_text = "深度学习是人工智能领域的重要技术，在计算机视觉和自然语言处理中应用广泛"
    result = analyzer.segment(complex_text, granularity=None, with_semantic=True)
    for word, pos, roles in result:
        print(f"  {word}/{pos} [{','.join(roles)}]")
    
    print()

def demo_adversarial_adapter():
    """
    演示基于对抗学习的低资源领域词法分析适配框架
    """
    print("=" * 60)
    print("演示2：基于对抗学习的低资源领域词法分析适配框架")
    print("=" * 60)
    
    # 初始化对抗学习适配器
    # 注意：需要实际的模型文件路径
    try:
        adapter = AdversarialAdapter(source_model_path="thulac/models/model_c_model.bin")
        
        # 生成伪标签示例
        target_texts = [
            "患者因头痛、发热3天入院",
            "CT检查显示肺部有阴影",
            "给予阿莫西林胶囊治疗"
        ]
        
        print("生成伪标签：")
        pseudo_data = adapter.generate_pseudo_labels(target_texts)
        for text, labels in pseudo_data:
            print(f"  文本：{text}")
            for word, pos, conf in labels:
                print(f"    {word}/{pos} (置信度：{conf:.2f})")
        
        print()
        print("对抗训练功能已初始化")
        
    except Exception as e:
        print(f"注意：对抗学习模块需要PyTorch支持，当前环境可能未安装。错误信息：{e}")
        print("请安装PyTorch后重试：pip install torch")
    
    print()

def demo_streaming_analyzer():
    """
    演示支持流式增量文本的实时词法分析引擎
    """
    print("=" * 60)
    print("演示3：支持流式增量文本的实时词法分析引擎")
    print("=" * 60)
    
    # 初始化流式分析器
    analyzer = StreamingAnalyzer(window_size=50)
    
    # 模拟流式输入
    streaming_texts = [
        "今天天气真",
        "好啊，我",
        "想去公园玩",
        "耍。明天",
        "打算去看",
        "电影"
    ]
    
    print("流式处理结果：")
    for i, text in enumerate(streaming_texts):
        results = analyzer.process(text)
        if results:
            print(f"  第{i+1}次输入：{text}")
            for word, _, pos in results:
                print(f"    {word}/{pos}")
    
    # 实时添加新词
    analyzer.add_new_word("公园玩耍", "v")
    
    # 刷新剩余内容
    final_results = analyzer.flush()
    if final_results:
        print(f"  最终结果：")
        for word, _, pos in final_results:
            print(f"    {word}/{pos}")
    
    print()

def demo_error_diagnosis():
    """
    演示词法分析与错误诊断的闭环反馈系统
    """
    print("=" * 60)
    print("演示4：词法分析与错误诊断的闭环反馈系统")
    print("=" * 60)
    
    # 初始化错误诊断系统
    eds = ErrorDiagnosisSystem()
    
    text = "我爱北京天安门"
    
    # 多模型分析
    model_results = eds.analyze_with_multiple_models(text)
    
    # 错误诊断
    errors = eds.diagnose_errors(text, model_results)
    
    print(f"输入文本：{text}")
    print()
    
    print("多模型分析结果：")
    for model_name, result in model_results.items():
        print(f"  {model_name}：")
        for item in result:
            if isinstance(item, tuple):
                if len(item) == 3:
                    word, _, pos = item
                else:
                    word, pos = item
                print(f"    {word}/{pos}")
    
    print()
    print("错误诊断结果：")
    if errors:
        for error in errors:
            print(f"  错误类型：{error['error_type']}")
            print(f"  置信度：{error['confidence']:.2f}")
    else:
        print("  未检测到错误")
    
    # 模拟纠错
    eds.add_correction(text, "boundary_error", [("我", "r"), ("爱", "v"), ("北京天安门", "ns")])
    
    print()
    print("高频错误模式：")
    patterns = eds.get_error_patterns(top_n=5)
    for pattern, count in patterns:
        print(f"  {pattern}：{count}次")
    
    print()

def demo_style_adaptive():
    """
    演示跨文体自适应的词法分析增强系统
    """
    print("=" * 60)
    print("演示5：跨文体自适应的词法分析增强系统")
    print("=" * 60)
    
    # 初始化跨文体分析器
    analyzer = StyleAdaptiveAnalyzer()
    
    # 不同文体示例
    texts = [
        ("新闻", "新华社北京10月1日电 今天是中华人民共和国成立70周年纪念日"),
        ("微博", "#国庆快乐# 今天去天安门看升旗了，人好多啊！@小明 😊"),
        ("论文", "深度学习模型在自然语言处理任务中的应用研究进展"),
        ("小说", "他站在天安门广场上，望着飘扬的五星红旗，心中充满了自豪")
    ]
    
    for style_name, text in texts:
        print(f"{style_name}文体：{text}")
        
        # 自动检测文体
        detected_style = analyzer._StyleAdaptiveAnalyzer__detect_style(text)
        print(f"  自动检测文体：{detected_style}")
        
        # 分析结果
        result = analyzer.analyze(text, style=style_name)
        print(f"  分析结果：")
        for word, pos in result:
            print(f"    {word}/{pos}")
        
        print()
    
    # 混合文体检测
    mixed_text = "新华社消息：#国庆阅兵# 今天的阅兵仪式非常壮观！@人民日报 报道说这是史上规模最大的一次"
    print(f"混合文体：{mixed_text}")
    
    result = analyzer.analyze(mixed_text, detect_mixed=True)
    print(f"  混合文体分析结果：")
    for word, pos in result:
        print(f"    {word}/{pos}")
    
    print()

def main():
    """
    主函数，运行所有演示
    """
    print("THULAC-Python新功能演示")
    print("=" * 60)
    
    # 运行各个演示
    demo_multi_granularity()
    demo_adversarial_adapter()
    demo_streaming_analyzer()
    demo_error_diagnosis()
    demo_style_adaptive()
    
    print("=" * 60)
    print("所有演示完成！")
    print("=" * 60)

if __name__ == "__main__":
    main()