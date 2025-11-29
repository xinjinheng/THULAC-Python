import logging
import os
import sys
import time
from logging.handlers import RotatingFileHandler

class Logger:
    def __init__(self, log_level=logging.INFO):
        self.logger = logging.getLogger('THULAC')
        self.logger.setLevel(log_level)
        
        # 创建日志目录
        log_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'logs')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 创建日志文件
        log_file = os.path.join(log_dir, 'thulac.log')
        
        # 创建一个RotatingFileHandler，最多备份5个日志文件，每个日志文件最大10MB
        file_handler = RotatingFileHandler(log_file, maxBytes=10*1024*1024, backupCount=5)
        
        # 创建一个StreamHandler，用于输出到控制台
        stream_handler = logging.StreamHandler()
        
        # 设置日志格式
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        stream_handler.setFormatter(formatter)
        
        # 添加处理器到logger
        self.logger.addHandler(file_handler)
        self.logger.addHandler(stream_handler)
        
    def debug(self, message):
        self.logger.debug(message)
        
    def info(self, message):
        self.logger.info(message)
        
    def warn(self, message):
        self.logger.warning(message)
        
    def error(self, message):
        self.logger.error(message)
        
    def critical(self, message):
        self.logger.critical(message)

# 初始化全局日志实例
logger = Logger()