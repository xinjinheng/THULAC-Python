#coding:utf-8
"""
基于对抗学习的低资源领域词法分析适配框架
针对医疗、古籍等标注数据稀缺的领域设计
"""

import torch
import torch.nn as nn
import torch.optim as optim
from ..character.CBModel import CBModel
from ..character.CBNGramFeature import CBNGramFeature
from ..base.Dat import Dat
import numpy as np

class AdversarialAdapter:
    def __init__(self, source_model_path, target_model_path=None):
        """
        初始化对抗学习适配器
        :param source_model_path: 源领域模型路径
        :param target_model_path: 目标领域模型路径（可选）
        """
        self.source_model_path = source_model_path
        self.target_model_path = target_model_path
        
        # 加载源领域模型
        self.source_model = CBModel(source_model_path)
        
        # 初始化共享特征提取器
        self.feature_extractor = self.__build_feature_extractor()
        
        # 初始化领域鉴别器
        self.domain_discriminator = self.__build_domain_discriminator()
        
        # 优化器
        self.optimizer_feature = optim.Adam(self.feature_extractor.parameters(), lr=1e-3)
        self.optimizer_discriminator = optim.Adam(self.domain_discriminator.parameters(), lr=1e-3)
        
        # 损失函数
        self.ce_loss = nn.CrossEntropyLoss()
        self.domain_loss = nn.BCELoss()
        
        # 特殊符号映射表
        self.special_symbol_map = self.__load_special_symbols()
    
    def __build_feature_extractor(self):
        """构建共享特征提取器"""
        # 基于CBModel的特征提取器
        class FeatureExtractor(nn.Module):
            def __init__(self, source_model):
                super().__init__()
                self.source_model = source_model
                # 可以添加额外的神经网络层
                self.fc1 = nn.Linear(source_model.f_size, 512)
                self.fc2 = nn.Linear(512, 256)
                self.relu = nn.ReLU()
            
            def forward(self, features):
                # 输入特征是n-gram特征
                x = self.fc1(features)
                x = self.relu(x)
                x = self.fc2(x)
                return x
        
        return FeatureExtractor(self.source_model)
    
    def __build_domain_discriminator(self):
        """构建领域鉴别器"""
        class DomainDiscriminator(nn.Module):
            def __init__(self, input_size=256):
                super().__init__()
                self.fc1 = nn.Linear(input_size, 128)
                self.fc2 = nn.Linear(128, 1)
                self.relu = nn.ReLU()
                self.sigmoid = nn.Sigmoid()
            
            def forward(self, x):
                x = self.fc1(x)
                x = self.relu(x)
                x = self.fc2(x)
                x = self.sigmoid(x)
                return x
        
        return DomainDiscriminator()
    
    def __load_special_symbols(self):
        """加载领域专属符号映射表"""
        # 示例：医疗编码、古籍异体字等
        return {
            # 医疗编码
            "ICD-10": "medical_code",
            "CT": "medical_term",
            "MRI": "medical_term",
            # 古籍异体字
            "𠮷": "吉",
            "囘": "回"
        }
    
    def __preprocess_special_symbols(self, text):
        """预处理特殊符号"""
        for symbol, replacement in self.special_symbol_map.items():
            if isinstance(replacement, str) and len(replacement) == 1:
                # 异体字替换
                text = text.replace(symbol, replacement)
            else:
                # 特殊术语标记
                text = re.sub(rf"{symbol}", f" {symbol} ", text)
        return text
    
    def generate_pseudo_labels(self, target_texts, confidence_threshold=0.8):
        """
        生成伪标签
        :param target_texts: 目标领域文本
        :param confidence_threshold: 置信度阈值
        :return: 伪标签数据
        """
        pseudo_data = []
        
        for text in target_texts:
            # 预处理特殊符号
            processed_text = self.__preprocess_special_symbols(text)
            
            # 使用源模型生成标签
            # 这里需要实现源模型的推理功能
            # 暂时使用简单的示例
            labels = self.__simple_pseudo_labeling(processed_text)
            
            # 过滤低置信度标签
            if labels and all(conf >= confidence_threshold for _, _, conf in labels):
                pseudo_data.append((processed_text, labels))
        
        return pseudo_data
    
    def __simple_pseudo_labeling(self, text):
        """简单的伪标签生成示例"""
        # 实际应使用源模型进行推理
        # 这里返回简单的示例
        words = text.split()
        labels = []
        for word in words:
            # 简单的置信度计算
            conf = 0.9 if len(word) > 1 else 0.7
            labels.append((word, "n", conf))  # 默认标记为名词
        return labels
    
    def adversarial_train(self, source_data, target_data, pseudo_data=None, epochs=10):
        """
        对抗训练
        :param source_data: 源领域数据
        :param target_data: 目标领域数据
        :param pseudo_data: 伪标签数据
        :param epochs: 训练轮数
        """
        for epoch in range(epochs):
            # 训练特征提取器和领域鉴别器
            self.feature_extractor.train()
            self.domain_discriminator.train()
            
            total_loss = 0.0
            
            # 混合源领域和目标领域数据
            combined_data = source_data + target_data
            np.random.shuffle(combined_data)
            
            for data in combined_data:
                text, labels = data
                
                # 提取特征
                features = self.__extract_features(text)
                
                # 领域标签：源领域为0，目标领域为1
                domain_label = torch.tensor([0.0] if data in source_data else [1.0])
                
                # 训练特征提取器
                self.optimizer_feature.zero_grad()
                extracted_features = self.feature_extractor(features)
                
                # 词法分析损失
                lex_loss = self.ce_loss(extracted_features, labels)
                
                # 领域鉴别损失（对抗损失）
                domain_pred = self.domain_discriminator(extracted_features.detach())
                domain_loss = self.domain_loss(domain_pred, domain_label)
                
                # 总损失
                loss = lex_loss + 0.1 * domain_loss  # 对抗损失权重
                loss.backward()
                self.optimizer_feature.step()
                
                # 训练领域鉴别器
                self.optimizer_discriminator.zero_grad()
                domain_pred = self.domain_discriminator(extracted_features.detach())
                domain_loss = self.domain_loss(domain_pred, domain_label)
                domain_loss.backward()
                self.optimizer_discriminator.step()
                
                total_loss += loss.item()
            
            print(f"Epoch {epoch+1}/{epochs}, Loss: {total_loss/len(combined_data):.4f}")
    
    def __extract_features(self, text):
        """提取n-gram特征"""
        # 这里需要实现CBNGramFeature的特征提取功能
        # 暂时返回随机特征
        return torch.randn(1, self.source_model.f_size)
    
    def save_target_model(self, path):
        """保存目标领域模型"""
        torch.save({
            'feature_extractor_state_dict': self.feature_extractor.state_dict(),
            'domain_discriminator_state_dict': self.domain_discriminator.state_dict()
        }, path)
    
    def load_target_model(self, path):
        """加载目标领域模型"""
        checkpoint = torch.load(path)
        self.feature_extractor.load_state_dict(checkpoint['feature_extractor_state_dict'])
        self.domain_discriminator.load_state_dict(checkpoint['domain_discriminator_state_dict'])