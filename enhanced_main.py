#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增強版威秀電影搶票程式主程式
包含完整的電影票選擇功能
"""

import logging
import sys
from enhanced_ticket_bot import EnhancedVieshowTicketBot
from utils.logger import setup_logger
from utils.notification import NotificationManager
import config

def main():
    """主程式 - 移除所有等待時間"""
    # 設置日誌
    setup_logger()
    logger = logging.getLogger(__name__)
    
    # 顯示程式標題
    print("=" * 60)
    print("🎬 威秀電影搶票機器人 - 極速版")
    print("=" * 60)
    
    # 檢查必要設定
    if not config.MOVIE_TITLE or not config.CINEMA_LOCATION:
        logger.error("請在 config.py 中設定 MOVIE_TITLE 和 CINEMA_LOCATION")
        sys.exit(1)
    
    # 顯示設定資訊
    logger.info(f"目標電影: {config.MOVIE_TITLE}")
    logger.info(f"目標影城: {config.CINEMA_LOCATION}")
    logger.info(f"目標日期: {config.SHOW_DATE}")
    logger.info(f"目標時間: {config.SHOW_TIME}")
    logger.info(f"票數: {config.TICKET_QUANTITY}")
    
    # 初始化通知管理器
    notification_manager = NotificationManager()
    
    # 初始化搶票機器人
    bot = EnhancedVieshowTicketBot()
    
    try:
        # 設置瀏覽器
        if not bot.setup_driver():
            logger.error("瀏覽器設置失敗，程式結束")
            sys.exit(1)
        
        # 開始搶票
        success = bot.start_ticketing()
        
        if success:
            logger.info("🎉 搶票成功！")
            notification_manager.send_success_notification()
        else:
            logger.error("❌ 搶票失敗")
            notification_manager.send_failure_notification()
            
    except KeyboardInterrupt:
        logger.info("使用者中斷程式")
    except Exception as e:
        logger.error(f"程式執行錯誤: {str(e)}")
        notification_manager.send_failure_notification()
    finally:
        # 保持程式與瀏覽器持續運行，直到使用者 Ctrl+C 結束
        logger.info("流程結束，持續保持執行。按 Ctrl+C 結束程式。")
        try:
            while True:
                pass
        except KeyboardInterrupt:
            logger.info("使用者結束程式，關閉瀏覽器...")
            bot.close()

if __name__ == "__main__":
    main()
