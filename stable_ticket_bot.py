#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
穩定版威秀電影搶票機器人
處理 stale element 和其他穩定性問題
"""

import time
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

from config import Config

class StableVieshowTicketBot:
    """穩定版威秀電影搶票機器人"""
    
    def __init__(self):
        self.driver = None
        self.wait = None
        self.logger = logging.getLogger(__name__)
        self.ua = UserAgent()
        
    def setup_driver(self):
        """設定瀏覽器驅動程式"""
        try:
            chrome_options = Options()
            
            # 設定 User-Agent
            chrome_options.add_argument(f'--user-agent={self.ua.random}')
            
            # 瀏覽器選項
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('--ignore-certificate-errors')
            chrome_options.add_argument('--ignore-ssl-errors')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            if Config.HEADLESS:
                chrome_options.add_argument('--headless')
            
            # 自動下載並設定 ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # 設定等待時間
            self.wait = WebDriverWait(self.driver, 15)
            
            # 隱藏自動化特徵
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.logger.info("瀏覽器驅動程式設定完成")
            return True
            
        except Exception as e:
            self.logger.error(f"設定瀏覽器驅動程式失敗: {str(e)}")
            return False
    
    def navigate_to_ticketing_page(self):
        """導航到訂票頁面"""
        try:
            self.logger.info("正在導航到威秀訂票頁面...")
            
            # 直接訪問訂票頁面
            self.driver.get("https://www.vscinemas.com.tw/vsTicketing/ticketing/ticket.aspx")
            time.sleep(5)
            
            self.logger.info(f"成功進入訂票頁面: {self.driver.title}")
            return True
            
        except Exception as e:
            self.logger.error(f"導航到訂票頁面失敗: {str(e)}")
            return False
    
    def safe_select_cinema(self, max_retries=3):
        """安全地選擇影城，處理 stale element 問題"""
        for attempt in range(max_retries):
            try:
                self.logger.info(f"正在選擇影城: {Config.CINEMA_LOCATION} (嘗試 {attempt + 1}/{max_retries})")
                
                # 等待影城下拉選單載入
                theater_select = self.wait.until(
                    EC.presence_of_element_located((By.ID, "theater"))
                )
                
                # 建立 Select 物件
                select = Select(theater_select)
                
                # 尋找目標影城
                target_cinema = None
                for option in select.options:
                    if Config.CINEMA_LOCATION.lower() in option.text.lower():
                        target_cinema = option
                        break
                
                if target_cinema:
                    select.select_by_visible_text(target_cinema.text)
                    self.logger.info(f"選擇影城: {target_cinema.text}")
                    
                    # 等待頁面重新載入
                    time.sleep(3)
                    return True
                else:
                    self.logger.error(f"找不到影城: {Config.CINEMA_LOCATION}")
                    return False
                    
            except StaleElementReferenceException:
                self.logger.warning(f"元素已過期，重新嘗試... (嘗試 {attempt + 1}/{max_retries})")
                time.sleep(2)
                continue
            except Exception as e:
                self.logger.error(f"選擇影城失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                return False
        
        return False
    
    def safe_wait_for_movie_list(self, max_retries=3):
        """安全地等待電影列表載入"""
        for attempt in range(max_retries):
            try:
                # 等待電影列表容器出現
                self.wait.until(
                    EC.presence_of_element_located((By.CLASS_NAME, "movieList"))
                )
                
                # 等待電影列表項目載入
                time.sleep(2)
                
                # 檢查是否有電影
                movie_items = self.driver.find_elements(By.CSS_SELECTOR, ".movieList li")
                
                if movie_items:
                    self.logger.info(f"找到 {len(movie_items)} 部電影")
                    return True
                else:
                    self.logger.warning("電影列表為空")
                    return False
                    
            except TimeoutException:
                self.logger.warning(f"等待電影列表超時，重新嘗試... (嘗試 {attempt + 1}/{max_retries})")
                time.sleep(2)
                continue
            except Exception as e:
                self.logger.error(f"等待電影列表失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                return False
        
        return False
    
    def safe_select_movie(self, max_retries=3):
        """安全地選擇電影"""
        for attempt in range(max_retries):
            try:
                self.logger.info(f"正在選擇電影: {Config.MOVIE_TITLE} (嘗試 {attempt + 1}/{max_retries})")
                
                # 等待電影列表載入
                if not self.safe_wait_for_movie_list():
                    return False
                
                # 重新獲取電影項目（避免 stale element）
                movie_items = self.driver.find_elements(By.CSS_SELECTOR, ".movieList li")
                
                target_movie = None
                for movie in movie_items:
                    try:
                        # 嘗試找到電影標題
                        title_element = movie.find_element(By.CSS_SELECTOR, "h3, .movie-title, .title")
                        title = title_element.text.strip()
                        
                        if Config.MOVIE_TITLE.lower() in title.lower():
                            target_movie = movie
                            break
                    except:
                        # 如果找不到標題元素，檢查整個電影項目的文字
                        movie_text = movie.text.strip()
                        if Config.MOVIE_TITLE.lower() in movie_text.lower():
                            target_movie = movie
                            break
                
                if target_movie:
                    # 點擊電影
                    target_movie.click()
                    self.logger.info("電影選擇成功")
                    
                    # 等待頁面更新
                    time.sleep(3)
                    return True
                else:
                    self.logger.error(f"找不到電影: {Config.MOVIE_TITLE}")
                    return False
                    
            except StaleElementReferenceException:
                self.logger.warning(f"元素已過期，重新嘗試... (嘗試 {attempt + 1}/{max_retries})")
                time.sleep(2)
                continue
            except Exception as e:
                self.logger.error(f"選擇電影失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                    continue
                return False
        
        return False
    
    def start_ticketing(self):
        """開始搶票流程"""
        try:
            # 設定瀏覽器
            if not self.setup_driver():
                return False
            
            # 導航到訂票頁面
            if not self.navigate_to_ticketing_page():
                return False
            
            # 選擇影城
            if not self.safe_select_cinema():
                self.logger.error("影城選擇失敗，無法繼續")
                return False
            
            # 選擇電影
            if not self.safe_select_movie():
                self.logger.warning("電影選擇失敗，繼續嘗試其他步驟")
            
            # 儲存頁面截圖和原始碼
            self.driver.save_screenshot("vieshow_final_page.png")
            with open("vieshow_final_page.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            
            self.logger.info("搶票流程完成，已儲存頁面截圖和原始碼")
            return True
            
        except Exception as e:
            self.logger.error(f"搶票流程失敗: {str(e)}")
            return False
        finally:
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass
    
    def __del__(self):
        """解構函數，確保瀏覽器關閉"""
        if hasattr(self, 'driver') and self.driver:
            try:
                self.driver.quit()
            except:
                pass
