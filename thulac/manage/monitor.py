import time
import psutil
import os
from collections import deque
import threading
from .logger import logger

class Monitor:
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.processed_chars = 0
        self.processed_lines = 0
        self.file_size = 0
        self.process = psutil.Process(os.getpid())
        self.performance_queue = deque(maxlen=100)
        
        # 内存监控相关
        self.memory_usage_history = deque(maxlen=100)
        self.memory_monitor_thread = None
        self.memory_monitor_running = False
        self.memory_monitor_interval = 1.0  # 1秒记录一次内存使用情况
        
    def start(self):
        """开始监控"""
        self.start_time = time.time()
        self.start_memory_monitor()
        logger.info("监控已开始")
        
    def stop(self):
        """停止监控"""
        self.end_time = time.time()
        self.stop_memory_monitor()
        logger.info("监控已停止")
        
    def start_memory_monitor(self):
        """启动内存监控线程"""
        if not self.memory_monitor_running:
            self.memory_monitor_running = True
            self.memory_monitor_thread = threading.Thread(target=self._memory_monitor_loop)
            self.memory_monitor_thread.daemon = True
            self.memory_monitor_thread.start()

    def stop_memory_monitor(self):
        """停止内存监控线程"""
        self.memory_monitor_running = False
        if self.memory_monitor_thread:
            self.memory_monitor_thread.join()

    def _memory_monitor_loop(self):
        """内存监控循环"""
        while self.memory_monitor_running:
            try:
                memory_usage = self.get_memory_usage()
                self.memory_usage_history.append(memory_usage)
                time.sleep(self.memory_monitor_interval)
            except Exception as e:
                logger.error(f"内存监控出错: {e}")
                break

    def update_progress(self, processed_bytes):
        """更新处理进度"""
        if self.file_size == 0:
            return 0.0
        progress = (processed_bytes / self.file_size) * 100
        logger.debug(f"处理进度: {progress:.2f}%")
        return progress
        
    def record_performance(self, text_length, is_file=False):
        """记录分词性能"""
        if self.start_time is None:
            self.start_time = time.time()
        
        self.end_time = time.time()
        elapsed_time = self.end_time - self.start_time
        
        if is_file:
            self.processed_chars += text_length
            self.processed_lines += 1
        else:
            self.processed_chars = text_length
            self.processed_lines = 1
        
        chars_per_second = self.processed_chars / elapsed_time
        logger.info(f"分词性能: {chars_per_second:.2f} 字符/秒, 已处理: {self.processed_chars} 字符, {self.processed_lines} 行")
        self.performance_queue.append((text_length, elapsed_time))
        
    def get_memory_usage(self):
        """获取当前内存使用情况（MB）"""
        memory_info = self.process.memory_info()
        return memory_info.rss / (1024 * 1024)
        
    def get_processed_stats(self):
        """获取已处理数据统计信息"""
        return {
            'processed_chars': self.processed_chars,
            'processed_lines': self.processed_lines,
            'memory_usage': self.get_memory_usage(),
            'elapsed_time': self.end_time - self.start_time if self.end_time else 0
        }
        
    def get_memory_stats(self):
        """获取内存使用统计信息"""
        if not self.memory_usage_history:
            return {"min_memory": 0, "max_memory": 0, "avg_memory": 0}
        
        min_memory = min(self.memory_usage_history)
        max_memory = max(self.memory_usage_history)
        avg_memory = sum(self.memory_usage_history) / len(self.memory_usage_history)
        
        return {
            "min_memory": min_memory,
            "max_memory": max_memory,
            "avg_memory": avg_memory
        }
        
    def set_file_size(self, file_size):
        """设置要处理的文件大小"""
        self.file_size = file_size
        logger.info(f"文件大小: {file_size} 字节")

# 初始化全局监控实例
monitor = Monitor()