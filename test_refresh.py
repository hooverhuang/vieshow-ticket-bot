#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試重新整理功能
"""

import logging
from enhanced_ticket_bot import EnhancedVieshowTicketBot
import config

def setup_logging():
    """設置日誌"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler()
        ]
    )

def test_refresh_functionality():
    """測試重新整理功能"""
    bot = None
    try:
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("🔍 開始測試重新整理功能")
        logger.info(f"目標電影: {config.MOVIE_TITLE}")
        logger.info(f"目標影城: {config.CINEMA_LOCATION}")
        logger.info(f"目標日期: {config.SHOW_DATE}")
        
        # 創建機器人實例
        bot = EnhancedVieshowTicketBot()
        
        # 設置 WebDriver
        logger.info("設置 WebDriver...")
        if not bot.setup_driver():
            logger.error("WebDriver 設置失敗")
            return False
        
        # 導航到訂票頁面
        logger.info("導航到訂票頁面...")
        if not bot.navigate_to_ticketing_page():
            logger.error("導航失敗")
            return False
        
        # 選擇影城
        logger.info("選擇影城...")
        if not bot.safe_select_cinema():
            logger.error("選擇影城失敗")
            return False
        
        # 等待電影列表
        logger.info("等待電影列表...")
        if not bot.wait_for_movie_list():
            logger.error("等待電影列表失敗")
            return False
        
        # 選擇電影
        logger.info("選擇電影...")
        if not bot.select_movie():
            logger.error("選擇電影失敗")
            return False
        
        # 測試日期選擇（包含重新整理功能）
        logger.info("開始測試日期選擇（包含重新整理功能）...")
        result = bot.select_date_and_time(max_refresh_attempts=3)  # 只測試3次
        
        if result:
            logger.info("✅ 日期選擇成功！")
        else:
            logger.info("❌ 日期選擇失敗")
        
        return result
        
    except Exception as e:
        logger.error(f"測試過程中發生錯誤: {str(e)}")
        return False
    finally:
        if bot:
            logger.info("關閉瀏覽器...")
            bot.close()

if __name__ == "__main__":
    test_refresh_functionality()
