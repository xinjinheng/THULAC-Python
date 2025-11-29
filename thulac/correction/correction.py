# coding=utf-8
"""
纠错模块，用于对文本进行纠错处理
"""
import logging
import traceback
from thulac.common import monitor

logger = logging.getLogger("thulac")

class Correction:
    """
    纠错类，用于对文本进行纠错处理
    """
    def __init__(self):
        """
        初始化纠错模块
        """
        try:
            logger.info("纠错模块初始化成功")
        except Exception as e:
            logger.error(f"纠错模块初始化失败: {e}")
            logger.error(traceback.format_exc())
            raise

    def correct(self, text):
        """
        纠错文本
        :param text: 待纠错文本
        :return: 纠错后的文本
        """
        if not text:
            logger.warning("纠错输入为空")
            return text
        
        start_time = monitor.start_timer()
        try:
            # 简单的纠错算法示例
            corrected = text
            # 常见错别字替换
            corrected = corrected.replace("我门", "我们")
            corrected = corrected.replace("你门", "你们")
            corrected = corrected.replace("他门", "他们")
            corrected = corrected.replace("地", "的")
            corrected = corrected.replace("得", "的")
            corrected = corrected.replace("再", "在")
            corrected = corrected.replace("做", "作")
            corrected = corrected.replace("那", "哪")
            corrected = corrected.replace("以经", "已经")
            corrected = corrected.replace("因该", "应该")
            
            monitor.record_performance(len(text), start_time)
            logger.debug(f"纠错完成，输入长度: {len(text)}")
            return corrected
        except Exception as e:
            logger.error(f"纠错失败: {e}")
            logger.error(traceback.format_exc())
            monitor.record_performance(len(text), start_time, error=True)
            raise

    def correct_batch(self, texts):
        """
        批量纠错文本
        :param texts: 待纠错文本列表
        :return: 纠错后的文本列表
        """
        if not texts:
            logger.warning("批量纠错输入为空")
            return []
        
        start_time = monitor.start_timer()
        total_length = sum(len(text) for text in texts)
        try:
            # 批量纠错：对每个文本应用相同的纠错规则
            corrected_texts = []
            for text in texts:
                corrected = text
                # 常见错别字替换
                corrected = corrected.replace("我门", "我们")
                corrected = corrected.replace("你门", "你们")
                corrected = corrected.replace("他门", "他们")
                corrected = corrected.replace("地", "的")
                corrected = corrected.replace("得", "的")
                corrected = corrected.replace("再", "在")
                corrected = corrected.replace("做", "作")
                corrected = corrected.replace("那", "哪")
                corrected = corrected.replace("以经", "已经")
                corrected = corrected.replace("因该", "应该")
                corrected_texts.append(corrected)
            
            monitor.record_performance(total_length, start_time)
            logger.debug(f"批量纠错完成，输入数量: {len(texts)}, 总长度: {total_length}")
            return corrected_texts
        except Exception as e:
            logger.error(f"批量纠错失败: {e}")
            logger.error(traceback.format_exc())
            monitor.record_performance(total_length, start_time, error=True)
            raise