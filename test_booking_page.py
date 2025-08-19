#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試 booking.aspx 頁面處理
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
            logging.FileHandler('test_booking_page.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def test_booking_page():
    """測試 booking.aspx 頁面處理"""
    bot = None
    try:
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("開始測試 booking.aspx 頁面處理")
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
        
        # 執行到 booking.aspx 頁面的步驟
        logger.info("開始執行到 booking.aspx 頁面的步驟...")
        
        if not bot.navigate_to_ticketing_page():
            logger.error("導航到訂票頁面失敗")
            return False
        
        if not bot.safe_select_cinema():
            logger.error("選擇影城失敗")
            return False
        
        if not bot.wait_for_movie_list():
            logger.error("等待電影列表失敗")
            return False
        
        if not bot.select_movie():
            logger.error("選擇電影失敗")
            return False
        
        if not bot.select_date_and_time():
            logger.error("選擇日期和時間失敗")
            return False
        
        if not bot.wait_for_booking_page():
            logger.error("等待進入 booking.aspx 頁面失敗")
            return False
        
        logger.info("成功進入 booking.aspx 頁面！")
        
        # 測試線上即時付款處理
        logger.info("開始測試線上即時付款處理...")
        if bot.select_online_payment():
            logger.info("線上即時付款處理成功！")
        else:
            logger.error("線上即時付款處理失敗")
            return False
        
        # 等待一下讓使用者看到結果
        logger.info("測試完成，等待 10 秒後關閉瀏覽器...")
        time.sleep(10)
        
        return True
        
    except Exception as e:
        logger.error(f"測試過程中發生錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        if bot:
            logger.info("關閉瀏覽器...")
            bot.close()

if __name__ == "__main__":
    success = test_booking_page()
    if success:
        print("✅ 測試成功！")
    else:
        print("❌ 測試失敗！")
