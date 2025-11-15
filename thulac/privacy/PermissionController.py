#coding:utf-8
"""
权限控制器
管理不同机构对分词结果的访问权限
"""
class PermissionController:
    def __init__(self):
        # 权限配置：{机构ID: {权限类型: 允许}}
        self.permissions = {}
        
        # 权限类型
        self.permission_types = {
            "medical": ["病症", "病历", "诊断"],
            "financial": ["信用卡", "银行", "存款"],
            "general": ["普通", "公开"]
        }
    
    def set_permission(self, org_id, permission_type):
        """
        设置机构权限
        """
        self.permissions[org_id] = permission_type
    
    def check_permission(self, org_id, data_type):
        """
        检查机构权限
        """
        if org_id not in self.permissions:
            return False
        
        org_permission = self.permissions[org_id]
        
        # 检查数据类型是否在权限范围内
        if org_permission == "general":
            return True
        
        if org_permission in self.permission_types:
            return data_type in self.permission_types[org_permission]
        
        return False
    
    def filter_by_permission(self, tokens, org_id):
        """
        根据权限过滤分词结果
        """
        filtered_tokens = []
        
        for token in tokens:
            word = token[0]
            pos = token[2]
            
            # 确定数据类型
            data_type = "general"
            
            if word.startswith("[病症]"):
                data_type = "medical"
            elif word.startswith("[ID]") or word.startswith("[phone]") or word.startswith("[email]"):
                data_type = "private"
            elif "信用卡" in word or "银行" in word:
                data_type = "financial"
            
            # 检查权限
            if self.check_permission(org_id, data_type) or data_type == "general":
                filtered_tokens.append(token)
            else:
                # 替换为权限不足标记
                filtered_tokens.append(("[权限不足]", "_", "x"))
        
        return filtered_tokens
    
    def embed_permission_tags(self, tokens, org_id):
        """
        在分词结果中嵌入权限标签
        """
        tagged_tokens = []
        
        for token in tokens:
            word = token[0]
            pos = token[2]
            
            # 确定数据类型
            data_type = "general"
            if word.startswith("[病症]"):
                data_type = "medical"
            elif word.startswith("[ID]"):
                data_type = "private"
            elif "信用卡" in word:
                data_type = "financial"
            
            # 检查权限
            has_permission = self.check_permission(org_id, data_type) or data_type == "general"
            permission_tag = "allowed" if has_permission else "denied"
            
            tagged_tokens.append((word, "_", pos, permission_tag))
        
        return tagged_tokens
    
    def process(self, tokens, org_id):
        """
        完整的权限处理流程
        """
        # 嵌入权限标签
        tagged = self.embed_permission_tags(tokens, org_id)
        
        # 过滤无权访问的内容
        filtered = self.filter_by_permission(tokens, org_id)
        
        return {
            "tagged_tokens": tagged,
            "filtered_tokens": filtered
        }
