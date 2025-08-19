#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
簡單測試恢復後的威秀搶票機器人
"""

import logging
import time
from enhanced_ticket_bot import EnhancedVieshowTicketBot
import config

def setup_logging():
    """設置日誌"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('simple_test_restored.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def test_bot():
    """測試機器人"""
    bot = None
    try:
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("開始測試恢復後的威秀搶票機器人")
        logger.info(f"目標電影: {config.MOVIE_TITLE}")
        logger.info(f"目標影城: {config.CINEMA_LOCATION}")
        logger.info(f"目標日期: {config.SHOW_DATE}")
        logger.info(f"目標時間: {config.SHOW_TIME}")
        logger.info(f"票數: {config.TICKET_QUANTITY}")
        
        # 創建機器人實例
        bot = EnhancedVieshowTicketBot()
        
        # 設置 WebDriver
        logger.info("設置 WebDriver...")
        bot.setup_driver()
        
        # 開始搶票流程
        logger.info("開始搶票流程...")
        success = bot.start_ticketing()
        
        if success:
            logger.info("搶票流程完成！")
        else:
            logger.error("搶票流程失敗！")
            
        # 等待一下讓使用者看到結果
        time.sleep(5)
        
    except Exception as e:
        logger.error(f"測試過程中發生錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        
    finally:
        if bot:
            logger.info("關閉瀏覽器...")
            bot.close()

if __name__ == "__main__":
    test_bot()
