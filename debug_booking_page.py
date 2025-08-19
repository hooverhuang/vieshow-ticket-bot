#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
調試 booking.aspx 頁面問題的腳本
"""

import logging
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
import config

def setup_logging():
    """設置日誌"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('debug_booking_page.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def debug_booking_page():
    """調試 booking.aspx 頁面"""
    driver = None
    try:
        setup_logging()
        logger = logging.getLogger(__name__)
        
        logger.info("開始調試 booking.aspx 頁面問題")
        
        # 設置 Chrome WebDriver
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        chrome_options.add_argument('--ignore-certificate-errors')
        chrome_options.add_argument('--ignore-ssl-errors')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        ua = UserAgent()
        chrome_options.add_argument(f'--user-agent={ua.random}')
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        # 設置等待
        driver.implicitly_wait(5)
        wait = WebDriverWait(driver, 20)
        
        logger.info("Chrome WebDriver 設置完成")
        
        # 導航到威秀網站
        logger.info("導航到威秀網站...")
        driver.get(config.VIESHOW_URL)
        time.sleep(3)
        
        logger.info(f"當前頁面: {driver.current_url}")
        
        # 選擇影城
        logger.info("嘗試選擇影城...")
        try:
            # 尋找影城選擇器
            cinema_selectors = [
                "//select[contains(@class,'form-control')]",
                "//select[@id='form-validation-field-0']",
                "//select[@name='cinema']",
                "//select"
            ]
            
            cinema_selected = False
            for selector in cinema_selectors:
                try:
                    selects = driver.find_elements(By.XPATH, selector)
                    for sel in selects:
                        try:
                            from selenium.webdriver.support.ui import Select
                            sel_obj = Select(sel)
                            for idx, opt in enumerate(sel_obj.options):
                                txt = (opt.text or '').strip()
                                if txt and config.CINEMA_LOCATION in txt:
                                    sel_obj.select_by_index(idx)
                                    logger.info(f"已選擇影城: {txt}")
                                    cinema_selected = True
                                    break
                            if cinema_selected:
                                break
                        except Exception:
                            continue
                    if cinema_selected:
                        break
                except Exception:
                    continue
            
            if not cinema_selected:
                logger.warning("無法通過下拉選單選擇影城，嘗試其他方法")
                
        except Exception as e:
            logger.error(f"選擇影城失敗: {str(e)}")
        
        # 等待電影列表載入
        time.sleep(3)
        
        # 選擇電影
        logger.info("嘗試選擇電影...")
        try:
            movie_selectors = [
                "//select[@id='form-validation-field-1']",
                "//select[contains(@class,'form-control')]",
                "//select[@name='movie']",
                "//select"
            ]
            
            movie_selected = False
            for selector in movie_selectors:
                try:
                    selects = driver.find_elements(By.XPATH, selector)
                    for sel in selects:
                        try:
                            from selenium.webdriver.support.ui import Select
                            sel_obj = Select(sel)
                            for idx, opt in enumerate(sel_obj.options):
                                txt = (opt.text or '').strip()
                                if txt and config.MOVIE_TITLE in txt:
                                    sel_obj.select_by_index(idx)
                                    logger.info(f"已選擇電影: {txt}")
                                    movie_selected = True
                                    break
                            if movie_selected:
                                break
                        except Exception:
                            continue
                    if movie_selected:
                        break
                except Exception:
                    continue
            
            if not movie_selected:
                logger.warning("無法通過下拉選單選擇電影，嘗試其他方法")
                
        except Exception as e:
            logger.error(f"選擇電影失敗: {str(e)}")
        
        # 等待頁面更新
        time.sleep(3)
        
        # 選擇日期
        logger.info("嘗試選擇日期...")
        try:
            date_selectors = [
                "//select[@id='form-validation-field-2']",
                "//select[@id='form-validation-field-1']",
                "//select[contains(@class,'form-control')]",
                "//select[@name='date']",
                "//select"
            ]
            
            date_selected = False
            for selector in date_selectors:
                try:
                    selects = driver.find_elements(By.XPATH, selector)
                    for sel in selects:
                        try:
                            from selenium.webdriver.support.ui import Select
                            sel_obj = Select(sel)
                            for idx, opt in enumerate(sel_obj.options):
                                txt = (opt.text or '').strip()
                                if txt and config.SHOW_DATE in txt:
                                    sel_obj.select_by_index(idx)
                                    logger.info(f"已選擇日期: {txt}")
                                    date_selected = True
                                    break
                            if date_selected:
                                break
                        except Exception:
                            continue
                    if date_selected:
                        break
                except Exception:
                    continue
            
            if not date_selected:
                logger.warning("無法通過下拉選單選擇日期，嘗試其他方法")
                
        except Exception as e:
            logger.error(f"選擇日期失敗: {str(e)}")
        
        # 等待頁面更新
        time.sleep(3)
        
        # 選擇時間
        logger.info("嘗試選擇時間...")
        try:
            time_selectors = [
                "//select[@id='form-validation-field-3']",
                "//select[contains(@class,'form-control')]",
                "//select[@name='time']",
                "//select"
            ]
            
            time_selected = False
            for selector in time_selectors:
                try:
                    selects = driver.find_elements(By.XPATH, selector)
                    for sel in selects:
                        try:
                            from selenium.webdriver.support.ui import Select
                            sel_obj = Select(sel)
                            for idx, opt in enumerate(sel_obj.options):
                                txt = (opt.text or '').strip()
                                if txt and config.SHOW_TIME in txt:
                                    sel_obj.select_by_index(idx)
                                    logger.info(f"已選擇時間: {txt}")
                                    time_selected = True
                                    break
                            if time_selected:
                                break
                        except Exception:
                            continue
                    if time_selected:
                        break
                except Exception:
                    continue
            
            if not time_selected:
                logger.warning("無法通過下拉選單選擇時間，嘗試其他方法")
                
        except Exception as e:
            logger.error(f"選擇時間失敗: {str(e)}")
        
        # 等待頁面導航
        logger.info("等待頁面導航...")
        time.sleep(5)
        
        # 檢查當前頁面狀態
        current_url = driver.current_url
        logger.info(f"當前頁面 URL: {current_url}")
        
        if "booking.aspx" in current_url:
            logger.info("成功進入 booking.aspx 頁面！")
            
            # 分析頁面內容
            logger.info("分析頁面內容...")
            
            # 檢查頁面標題
            try:
                title = driver.title
                logger.info(f"頁面標題: {title}")
            except Exception:
                pass
            
            # 檢查關鍵元素
            key_elements = [
                ("線上即時付款連結", "//a[@href='#bookNormal']"),
                ("bookNormal 區塊", "//div[@id='bookNormal']"),
                ("同意 checkbox", "//input[@name='agree']"),
                ("提交按鈕", "//input[@type='submit']"),
                ("表單", "//form"),
                ("頁面內容", "//body")
            ]
            
            for name, xpath in key_elements:
                try:
                    elements = driver.find_elements(By.XPATH, xpath)
                    if elements:
                        logger.info(f"找到 {name}: {len(elements)} 個")
                        for i, elem in enumerate(elements[:3]):  # 只顯示前3個
                            try:
                                text = elem.text[:100] if elem.text else "無文字"
                                logger.info(f"  {name} {i+1}: {text}")
                            except Exception:
                                logger.info(f"  {name} {i+1}: 無法取得文字")
                    else:
                        logger.warning(f"未找到 {name}")
                except Exception as e:
                    logger.error(f"檢查 {name} 失敗: {str(e)}")
            
            # 嘗試點擊線上即時付款
            logger.info("嘗試點擊線上即時付款...")
            try:
                payment_link = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='#bookNormal']")))
                driver.execute_script("arguments[0].scrollIntoView({block:'center'});", payment_link)
                time.sleep(1)
                payment_link.click()
                logger.info("已點擊線上即時付款")
                
                # 等待 bookNormal 區塊顯示
                time.sleep(2)
                
                # 檢查 bookNormal 區塊
                try:
                    book_normal = driver.find_element(By.ID, "bookNormal")
                    logger.info(f"bookNormal 區塊狀態: class={book_normal.get_attribute('class')}, style={book_normal.get_attribute('style')}")
                    
                    if book_normal.is_displayed():
                        logger.info("bookNormal 區塊已顯示")
                        
                        # 嘗試勾選同意
                        try:
                            agree_checkbox = driver.find_element(By.NAME, "agree")
                            if not agree_checkbox.is_selected():
                                agree_checkbox.click()
                                logger.info("已勾選同意條款")
                            else:
                                logger.info("同意條款已經勾選")
                        except Exception as e:
                            logger.warning(f"勾選同意條款失敗: {str(e)}")
                        
                        # 嘗試點擊提交
                        try:
                            submit_btn = driver.find_element(By.XPATH, "//input[@type='submit']")
                            if submit_btn.is_displayed() and submit_btn.is_enabled():
                                logger.info("找到提交按鈕，準備點擊...")
                                driver.execute_script("arguments[0].scrollIntoView({block:'center'});", submit_btn)
                                time.sleep(1)
                                submit_btn.click()
                                logger.info("已點擊提交按鈕")
                                
                                # 等待跳轉
                                time.sleep(5)
                                new_url = driver.current_url
                                logger.info(f"點擊提交後的新 URL: {new_url}")
                                
                                if "sales.vscinemas.com.tw" in new_url or "VieShowTicketT2" in new_url:
                                    logger.info("成功跳轉到銷售站！")
                                else:
                                    logger.warning("仍在原頁面，可能跳轉失敗")
                            else:
                                logger.warning("提交按鈕不可見或不可點擊")
                        except Exception as e:
                            logger.error(f"點擊提交按鈕失敗: {str(e)}")
                    else:
                        logger.warning("bookNormal 區塊未顯示")
                        
                except Exception as e:
                    logger.error(f"檢查 bookNormal 區塊失敗: {str(e)}")
                
            except Exception as e:
                logger.error(f"點擊線上即時付款失敗: {str(e)}")
            
        else:
            logger.warning("未能進入 booking.aspx 頁面")
            
            # 檢查是否有彈出視窗
            if len(driver.window_handles) > 1:
                logger.info("發現多個視窗，檢查是否有 booking.aspx")
                for i, handle in enumerate(driver.window_handles):
                    try:
                        driver.switch_to.window(handle)
                        url = driver.current_url
                        logger.info(f"視窗 {i+1}: {url}")
                        if "booking.aspx" in url:
                            logger.info(f"在視窗 {i+1} 中發現 booking.aspx！")
                            break
                    except Exception:
                        continue
                # 切換回原視窗
                driver.switch_to.window(driver.window_handles[0])
        
        # 等待使用者查看
        logger.info("調試完成，等待 10 秒後關閉瀏覽器...")
        time.sleep(10)
        
    except Exception as e:
        logger.error(f"調試過程中發生錯誤: {str(e)}")
        import traceback
        traceback.print_exc()
        
    finally:
        if driver:
            logger.info("關閉瀏覽器...")
            driver.quit()

if __name__ == "__main__":
    debug_booking_page()
