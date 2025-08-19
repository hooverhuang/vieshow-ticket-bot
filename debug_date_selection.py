#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
調試日期選擇問題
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
            logging.FileHandler('debug_date_selection.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def debug_date_selection():
    """調試日期選擇問題"""
    bot = None
    try:
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("🔍 開始調試日期選擇問題")
        logger.info(f"目標電影: {config.MOVIE_TITLE}")
        logger.info(f"目標影城: {config.CINEMA_LOCATION}")
        logger.info(f"目標日期: {config.SHOW_DATE}")
        logger.info(f"目標時間: {config.SHOW_TIME}")
        
        # 創建機器人實例
        bot = EnhancedVieshowTicketBot()
        
        # 設置 WebDriver
        logger.info("設置 WebDriver...")
        bot.setup_driver()
        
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
        
        # 等待頁面載入
        logger.info("等待頁面載入...")
        time.sleep(3)
        
        # 調試日期選擇
        logger.info("開始調試日期選擇...")
        
        # 執行 JavaScript 調試
        debug_result = bot.driver.execute_script("""
            try {
                console.log('=== 日期選擇調試開始 ===');
                
                const targetDate = arguments[0];
                console.log('目標日期:', targetDate);
                
                // 檢查所有可能的日期選擇器
                const selectors = [
                    'select[name*="date"]',
                    'select[id*="date"]',
                    'select[name*="Date"]',
                    'select[id*="Date"]',
                    '.date-select',
                    '[class*="date"]'
                ];
                
                let dateSelect = null;
                for (const sel of selectors) {
                    const found = document.querySelector(sel);
                    if (found) {
                        dateSelect = found;
                        console.log('找到日期選擇器:', sel);
                        break;
                    }
                }
                
                if (dateSelect) {
                    console.log('日期選擇器元素:', dateSelect);
                    console.log('所有選項:');
                    for (let i = 0; i < dateSelect.options.length; i++) {
                        const opt = dateSelect.options[i];
                        console.log(`  ${i}: value="${opt.value}" text="${opt.text}"`);
                    }
                    
                    // 檢查當前選中的值
                    console.log('當前選中值:', dateSelect.value);
                    console.log('當前選中文字:', dateSelect.options[dateSelect.selectedIndex]?.text);
                }
                
                // 檢查 movieDay 區塊
                const movieDays = document.querySelectorAll('.movieDay');
                console.log('找到 movieDay 區塊數量:', movieDays.length);
                
                for (let i = 0; i < movieDays.length; i++) {
                    const day = movieDays[i];
                    const h4 = day.querySelector('h4');
                    if (h4) {
                        console.log(`movieDay ${i+1}:`, h4.textContent.trim());
                        
                        // 檢查場次連結
                        const links = day.querySelectorAll('a');
                        console.log(`  場次連結數量: ${links.length}`);
                        for (let j = 0; j < links.length; j++) {
                            const link = links[j];
                            console.log(`    場次 ${j+1}:`, link.textContent.trim(), 'href:', link.href);
                        }
                    }
                }
                
                // 正規化函數測試
                function testNormDate(dateStr) {
                    console.log('測試正規化:', dateStr);
                    
                    // 移除星期資訊
                    const clean = dateStr.replace(/\\([^)]*\\)/g, '').trim();
                    console.log('  移除星期後:', clean);
                    
                    // 支援多種格式
                    let year, month, day;
                    
                    // 格式 1: 2025/08/19
                    const slashMatch = clean.match(/(\\d{4})\\/(\\d{1,2})\\/(\\d{1,2})/);
                    if (slashMatch) {
                        year = slashMatch[1];
                        month = slashMatch[2];
                        day = slashMatch[3];
                        console.log('  斜線格式匹配:', year, month, day);
                    } else {
                        // 格式 2: 2025-08-19
                        const dashMatch = clean.match(/(\\d{4})-(\\d{1,2})-(\\d{1,2})/);
                        if (dashMatch) {
                            year = dashMatch[1];
                            month = dashMatch[2];
                            day = dashMatch[3];
                            console.log('  橫線格式匹配:', year, month, day);
                        }
                    }
                    
                    if (year && month && day) {
                        const normalized = year + String(parseInt(month)).padStart(2, '0') + String(parseInt(day)).padStart(2, '0');
                        console.log('  正規化結果:', normalized);
                        return normalized;
                    }
                    
                    console.log('  正規化失敗');
                    return '';
                }
                
                // 測試目標日期
                const targetNorm = testNormDate(targetDate);
                console.log('目標日期正規化結果:', targetNorm);
                
                // 測試頁面上的日期
                if (dateSelect) {
                    for (let i = 0; i < dateSelect.options.length; i++) {
                        const opt = dateSelect.options[i];
                        const optNorm = testNormDate(opt.value);
                        console.log(`選項 ${i} 正規化: "${opt.value}" -> "${optNorm}"`);
                        
                        if (optNorm === targetNorm) {
                            console.log('  ✅ 匹配成功！');
                        } else {
                            console.log('  ❌ 不匹配');
                        }
                    }
                }
                
                console.log('=== 日期選擇調試結束 ===');
                return {
                    success: true,
                    targetDate: targetDate,
                    targetNorm: targetNorm,
                    dateSelectFound: !!dateSelect,
                    movieDayCount: movieDays.length
                };
                
            } catch (e) {
                console.error('調試過程發生錯誤:', e);
                return {
                    success: false,
                    error: e.message
                };
            }
        """, config.SHOW_DATE)
        
        logger.info(f"調試結果: {debug_result}")
        
        # 等待一下讓使用者看到結果
        time.sleep(5)
        
        return True
        
    except Exception as e:
        logger.error(f"調試過程中發生錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        if bot:
            logger.info("關閉瀏覽器...")
            bot.close()

if __name__ == "__main__":
    print("🔍 啟動日期選擇調試...")
    success = debug_date_selection()
    if success:
        print("🔍 調試完成！")
    else:
        print("❌ 調試失敗！")
