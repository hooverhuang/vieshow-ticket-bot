#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日誌管理模組
"""

import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

def setup_logger(name='vieshow_bot', level=logging.INFO):
    """設定日誌記錄器"""
    
    # 建立 logs 目錄
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    # 建立記錄器
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # 避免重複添加處理器
    if logger.handlers:
        return logger
    
    # 建立格式化器
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 檔案處理器（輪轉日誌）
    file_handler = RotatingFileHandler(
        f'logs/vieshow_bot_{datetime.now().strftime("%Y%m%d")}.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    
    # 控制台處理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    
    # 添加處理器到記錄器
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger
