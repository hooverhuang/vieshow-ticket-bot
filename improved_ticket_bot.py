#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
改進版威秀電影搶票機器人
處理實際的威秀網站結構和問題
"""

import time
import random
import logging
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

from config import Config

class ImprovedVieshowTicketBot:
    """改進版威秀電影搶票機器人"""
    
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
            chrome_options.add_argument('--ignore-certificate-errors')  # 忽略 SSL 憑證錯誤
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
    
    def navigate_to_vieshow(self):
        """導航到威秀網站"""
        try:
            self.logger.info("正在導航到威秀網站...")
            
            # 先訪問主頁
            self.driver.get("https://www.vscinemas.com.tw")
            time.sleep(3)
            
            self.logger.info(f"成功載入威秀首頁: {self.driver.title}")
            
            # 尋找訂票連結
            ticketing_links = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='ticketing']")
            
            if ticketing_links:
                # 點擊第一個訂票連結
                ticketing_links[0].click()
                time.sleep(5)
                
                self.logger.info(f"成功進入訂票頁面: {self.driver.title}")
                return True
            else:
                # 如果找不到訂票連結，嘗試直接訪問
                self.driver.get("https://www.vscinemas.com.tw/vsTicketing/ticketing/ticket.aspx")
                time.sleep(5)
                
                self.logger.info(f"直接訪問訂票頁面: {self.driver.title}")
                return True
                
        except Exception as e:
            self.logger.error(f"導航到威秀網站失敗: {str(e)}")
            return False
    
    def wait_for_page_load(self, timeout=10):
        """等待頁面載入完成"""
        try:
            self.wait.until(lambda driver: driver.execute_script("return document.readyState") == "complete")
            time.sleep(2)  # 額外等待
            return True
        except:
            return False
    
    def find_element_safe(self, selector, by=By.CSS_SELECTOR, timeout=5):
        """安全地尋找元素"""
        try:
            wait = WebDriverWait(self.driver, timeout)
            return wait.until(EC.presence_of_element_located((by, selector)))
        except:
            return None
    
    def find_elements_safe(self, selector, by=By.CSS_SELECTOR, timeout=5):
        """安全地尋找多個元素"""
        try:
            wait = WebDriverWait(self.driver, timeout)
            return wait.until(EC.presence_of_all_elements_located((by, selector)))
        except:
            return []
    
    def click_element_safe(self, element):
        """安全地點擊元素"""
        try:
            # 滾動到元素位置
            self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
            time.sleep(0.5)
            
            # 嘗試點擊
            element.click()
            time.sleep(1)
            return True
        except Exception as e:
            self.logger.warning(f"點擊元素失敗: {str(e)}")
            try:
                # 使用 JavaScript 點擊
                self.driver.execute_script("arguments[0].click();", element)
                time.sleep(1)
                return True
            except:
                return False
    
    def select_movie_improved(self):
        """改進的電影選擇功能"""
        try:
            self.logger.info(f"正在選擇電影: {Config.MOVIE_TITLE}")
            
            # 等待頁面載入
            self.wait_for_page_load()
            
            # 嘗試多種可能的選擇器
            movie_selectors = [
                "select[name*='movie']",
                "select[id*='movie']",
                ".movie-select",
                ".film-select",
                "[class*='movie']",
                "[class*='film']"
            ]
            
            movie_element = None
            for selector in movie_selectors:
                movie_element = self.find_element_safe(selector)
                if movie_element:
                    self.logger.info(f"找到電影選擇元素: {selector}")
                    break
            
            if movie_element:
                # 如果是下拉選單
                if movie_element.tag_name == "select":
                    from selenium.webdriver.support.ui import Select
                    select = Select(movie_element)
                    
                    # 尋找包含目標電影名稱的選項
                    for option in select.options:
                        if Config.MOVIE_TITLE.lower() in option.text.lower():
                            select.select_by_visible_text(option.text)
                            self.logger.info(f"選擇電影: {option.text}")
                            return True
                    
                    self.logger.error(f"在下拉選單中找不到電影: {Config.MOVIE_TITLE}")
                    return False
                else:
                    # 如果是其他類型的元素
                    self.click_element_safe(movie_element)
                    return True
            else:
                self.logger.error("找不到電影選擇元素")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇電影失敗: {str(e)}")
            return False
    
    def select_cinema_improved(self):
        """改進的影城選擇功能"""
        try:
            self.logger.info(f"正在選擇影城: {Config.CINEMA_LOCATION}")
            
            # 嘗試多種可能的選擇器
            cinema_selectors = [
                "select[name*='cinema']",
                "select[id*='cinema']",
                "select[name*='theater']",
                "select[id*='theater']",
                ".cinema-select",
                ".theater-select"
            ]
            
            cinema_element = None
            for selector in cinema_selectors:
                cinema_element = self.find_element_safe(selector)
                if cinema_element:
                    self.logger.info(f"找到影城選擇元素: {selector}")
                    break
            
            if cinema_element:
                from selenium.webdriver.support.ui import Select
                select = Select(cinema_element)
                
                # 尋找包含目標影城的選項
                for option in select.options:
                    if Config.CINEMA_LOCATION.lower() in option.text.lower():
                        select.select_by_visible_text(option.text)
                        self.logger.info(f"選擇影城: {option.text}")
                        return True
                
                self.logger.error(f"找不到影城: {Config.CINEMA_LOCATION}")
                return False
            else:
                self.logger.error("找不到影城選擇元素")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇影城失敗: {str(e)}")
            return False
    
    def select_date_improved(self):
        """改進的日期選擇功能"""
        try:
            self.logger.info(f"正在選擇日期: {Config.SHOW_DATE}")
            
            # 嘗試多種可能的選擇器
            date_selectors = [
                "input[name*='date']",
                "input[id*='date']",
                "select[name*='date']",
                "select[id*='date']",
                ".date-picker",
                ".date-select"
            ]
            
            date_element = None
            for selector in date_selectors:
                date_element = self.find_element_safe(selector)
                if date_element:
                    self.logger.info(f"找到日期選擇元素: {selector}")
                    break
            
            if date_element:
                if date_element.tag_name == "input":
                    # 如果是輸入框，直接輸入日期
                    date_element.clear()
                    date_element.send_keys(Config.SHOW_DATE)
                    self.logger.info(f"輸入日期: {Config.SHOW_DATE}")
                    return True
                elif date_element.tag_name == "select":
                    # 如果是下拉選單
                    from selenium.webdriver.support.ui import Select
                    select = Select(date_element)
                    
                    # 尋找對應的日期選項
                    for option in select.options:
                        if Config.SHOW_DATE in option.text or option.get_attribute("value") == Config.SHOW_DATE:
                            select.select_by_visible_text(option.text)
                            self.logger.info(f"選擇日期: {option.text}")
                            return True
                
                self.logger.error(f"找不到日期: {Config.SHOW_DATE}")
                return False
            else:
                self.logger.error("找不到日期選擇元素")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇日期失敗: {str(e)}")
            return False
    
    def select_time_improved(self):
        """改進的時間選擇功能"""
        try:
            self.logger.info(f"正在選擇時間: {Config.SHOW_TIME}")
            
            # 嘗試多種可能的選擇器
            time_selectors = [
                "select[name*='time']",
                "select[id*='time']",
                "select[name*='session']",
                "select[id*='session']",
                ".time-select",
                ".session-select"
            ]
            
            time_element = None
            for selector in time_selectors:
                time_element = self.find_element_safe(selector)
                if time_element:
                    self.logger.info(f"找到時間選擇元素: {selector}")
                    break
            
            if time_element:
                from selenium.webdriver.support.ui import Select
                select = Select(time_element)
                
                # 尋找包含目標時間的選項
                for option in select.options:
                    if Config.SHOW_TIME in option.text:
                        select.select_by_visible_text(option.text)
                        self.logger.info(f"選擇時間: {option.text}")
                        return True
                
                self.logger.error(f"找不到時間: {Config.SHOW_TIME}")
                return False
            else:
                self.logger.error("找不到時間選擇元素")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇時間失敗: {str(e)}")
            return False
    
    def fill_personal_info_improved(self):
        """改進的個人資訊填寫功能"""
        try:
            self.logger.info("正在填寫個人資訊...")
            
            # 姓名
            name_selectors = ["input[name*='name']", "input[id*='name']", "#name", ".name-input"]
            name_element = None
            for selector in name_selectors:
                name_element = self.find_element_safe(selector)
                if name_element:
                    break
            
            if name_element:
                name_element.clear()
                name_element.send_keys(Config.USER_INFO['name'])
                self.logger.info("填寫姓名完成")
            
            # 電話
            phone_selectors = ["input[name*='phone']", "input[id*='phone']", "#phone", ".phone-input"]
            phone_element = None
            for selector in phone_selectors:
                phone_element = self.find_element_safe(selector)
                if phone_element:
                    break
            
            if phone_element:
                phone_element.clear()
                phone_element.send_keys(Config.USER_INFO['phone'])
                self.logger.info("填寫電話完成")
            
            # 信箱
            email_selectors = ["input[name*='email']", "input[id*='email']", "#email", ".email-input"]
            email_element = None
            for selector in email_selectors:
                email_element = self.find_element_safe(selector)
                if email_element:
                    break
            
            if email_element:
                email_element.clear()
                email_element.send_keys(Config.USER_INFO['email'])
                self.logger.info("填寫信箱完成")
            
            return True
            
        except Exception as e:
            self.logger.error(f"填寫個人資訊失敗: {str(e)}")
            return False
    
    def start_ticketing_improved(self):
        """改進的搶票流程"""
        try:
            # 設定瀏覽器
            if not self.setup_driver():
                return False
            
            # 導航到威秀網站
            if not self.navigate_to_vieshow():
                return False
            
            # 等待頁面載入
            self.wait_for_page_load()
            
            # 選擇電影
            if not self.select_movie_improved():
                self.logger.warning("電影選擇失敗，繼續嘗試其他步驟")
            
            # 選擇影城
            if not self.select_cinema_improved():
                self.logger.warning("影城選擇失敗，繼續嘗試其他步驟")
            
            # 選擇日期
            if not self.select_date_improved():
                self.logger.warning("日期選擇失敗，繼續嘗試其他步驟")
            
            # 選擇時間
            if not self.select_time_improved():
                self.logger.warning("時間選擇失敗，繼續嘗試其他步驟")
            
            # 填寫個人資訊
            if not self.fill_personal_info_improved():
                self.logger.warning("個人資訊填寫失敗")
            
            # 儲存頁面截圖以供分析
            self.driver.save_screenshot("vieshow_page.png")
            self.logger.info("頁面截圖已儲存到 vieshow_page.png")
            
            # 儲存頁面原始碼
            with open("vieshow_current_page.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            self.logger.info("頁面原始碼已儲存到 vieshow_current_page.html")
            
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
