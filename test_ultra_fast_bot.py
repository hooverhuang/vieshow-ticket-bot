#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試超快速版本的威秀搶票機器人（極少等待）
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
            logging.FileHandler('test_ultra_fast_bot.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def test_ultra_fast_bot():
    """測試超快速版本的機器人"""
    bot = None
    try:
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("🚀 開始測試超快速版本的威秀搶票機器人（極少等待）")
        logger.info(f"目標電影: {config.MOVIE_TITLE}")
        logger.info(f"目標影城: {config.CINEMA_LOCATION}")
        logger.info(f"目標日期: {config.SHOW_DATE}")
        logger.info(f"目標時間: {config.SHOW_TIME}")
        logger.info(f"票數: {config.TICKET_QUANTITY}")
        
        # 記錄開始時間
        start_time = time.time()
        
        # 創建機器人實例
        bot = EnhancedVieshowTicketBot()
        
        # 設置 WebDriver
        logger.info("設置 WebDriver...")
        bot.setup_driver()
        
        # 開始搶票流程
        logger.info("開始超快速搶票流程...")
        success = bot.start_ticketing()
        
        # 記錄結束時間
        end_time = time.time()
        total_time = end_time - start_time
        
        if success:
            logger.info(f"🚀 超快速搶票流程完成！總耗時: {total_time:.2f} 秒")
            logger.info(f"⚡ 平均每步驟耗時: {total_time/8:.2f} 秒")
        else:
            logger.error(f"❌ 超快速搶票流程失敗！總耗時: {total_time:.2f} 秒")
            
        # 等待一下讓使用者看到結果
        time.sleep(3)
        
        return success
        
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
    print("🚀 啟動超快速版本測試...")
    success = test_ultra_fast_bot()
    if success:
        print("🚀 超快速版本測試成功！")
    else:
        print("❌ 超快速版本測試失敗！")
