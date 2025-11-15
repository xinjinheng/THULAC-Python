#coding:utf-8
"""
多模态处理器
整合语音、OCR等多种模态的文本处理
"""
from .AudioProcessor import AudioProcessor
from .OCRProcessor import OCRProcessor
from .SemanticAligner import BasicSemanticAligner

class MultimodalProcessor:
    def __init__(self):
        self.audio_processor = AudioProcessor()
        self.ocr_processor = OCRProcessor()
        self.semantic_aligner = BasicSemanticAligner()
    
    def process_audio_text(self, audio_text, acoustic_features=None):
        """
        处理语音转写文本
        """
        return self.audio_processor.process(audio_text, acoustic_features)
    
    def process_ocr_text(self, ocr_text, confidence_scores=None, context=None):
        """
        处理OCR识别文本
        """
        return self.ocr_processor.process(ocr_text, confidence_scores, context)
    
    def process_text(self, text, modal_type="text", **kwargs):
        """
        处理不同类型的文本
        """
        if modal_type == "audio":
            return self.process_audio_text(text, kwargs.get("acoustic_features"))
        elif modal_type == "ocr":
            return self.process_ocr_text(text, kwargs.get("confidence_scores"), kwargs.get("context"))
        else:  # 普通文本
            return {"text": text, "original_text": text}
    
    def align_semantics(self, multimodal_results, context=None):
        """
        对齐多模态语义
        """
        return self.semantic_aligner.process(multimodal_results, context)
    
    def integrate_process(self, inputs, context=None):
        """
        完整的多模态整合处理流程
        :param inputs: 多模态输入列表，每个元素包含text和type
        :param context: 上下文信息
        :return: 整合处理后的结果
        """
        processed_results = {}
        all_texts = []
        
        # 处理各个模态的文本
        for input_data in inputs:
            text = input_data["text"]
            modal_type = input_data["type"]
            
            processed = self.process_text(text, modal_type, **input_data.get("params", {}))
            processed_results[modal_type] = processed
            all_texts.append(processed["text"])
        
        # 合并所有文本
        merged_text = "".join(all_texts)
        
        # 语义对齐
        alignment_input = {}
        for modal_type, result in processed_results.items():
            alignment_input[modal_type] = result["text"]
        
        aligned = self.align_semantics(alignment_input, context)
        
        return {
            "processed_results": processed_results,
            "merged_text": merged_text,
            "semantic_aligned": aligned
        }
