#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基於威秀網站實際結構的搶票機器人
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
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

from config import Config

class RealisticVieshowTicketBot:
    """基於威秀網站實際結構的搶票機器人"""
    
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
    
    def select_cinema(self):
        """選擇影城"""
        try:
            self.logger.info(f"正在選擇影城: {Config.CINEMA_LOCATION}")
            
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
                
        except Exception as e:
            self.logger.error(f"選擇影城失敗: {str(e)}")
            return False
    
    def wait_for_movie_list(self):
        """等待電影列表載入"""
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
                
        except Exception as e:
            self.logger.error(f"等待電影列表失敗: {str(e)}")
            return False
    
    def select_movie(self):
        """選擇電影"""
        try:
            self.logger.info(f"正在選擇電影: {Config.MOVIE_TITLE}")
            
            # 等待電影列表載入
            if not self.wait_for_movie_list():
                return False
            
            # 尋找電影項目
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
                
        except Exception as e:
            self.logger.error(f"選擇電影失敗: {str(e)}")
            return False
    
    def select_date_and_time(self):
        """選擇日期和時間"""
        try:
            self.logger.info(f"正在選擇日期: {Config.SHOW_DATE} 時間: {Config.SHOW_TIME}")
            
            # 等待日期選擇器載入
            time.sleep(2)
            
            # 尋找日期選擇器
            date_selectors = [
                "select[name*='date']",
                "select[id*='date']",
                ".date-select",
                "[class*='date']"
            ]
            
            date_element = None
            for selector in date_selectors:
                try:
                    date_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if date_element:
                        break
                except:
                    continue
            
            if date_element:
                select = Select(date_element)
                
                # 尋找對應的日期
                for option in select.options:
                    if Config.SHOW_DATE in option.text or option.get_attribute("value") == Config.SHOW_DATE:
                        select.select_by_visible_text(option.text)
                        self.logger.info(f"選擇日期: {option.text}")
                        break
                
                time.sleep(2)
            
            # 尋找時間選擇器
            time_selectors = [
                "select[name*='time']",
                "select[name*='session']",
                "select[id*='time']",
                "select[id*='session']",
                ".time-select",
                ".session-select"
            ]
            
            time_element = None
            for selector in time_selectors:
                try:
                    time_element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if time_element:
                        break
                except:
                    continue
            
            if time_element:
                select = Select(time_element)
                
                # 尋找對應的時間
                for option in select.options:
                    if Config.SHOW_TIME in option.text:
                        select.select_by_visible_text(option.text)
                        self.logger.info(f"選擇時間: {option.text}")
                        break
                
                time.sleep(2)
            
            return True
            
        except Exception as e:
            self.logger.error(f"選擇日期和時間失敗: {str(e)}")
            return False
    
    def select_seats(self):
        """選擇座位"""
        try:
            self.logger.info("正在選擇座位...")
            
            # 等待座位圖載入
            time.sleep(3)
            
            # 尋找座位選擇器
            seat_selectors = [
                ".seat-map",
                ".seat-selection",
                "[class*='seat']",
                ".seat-available"
            ]
            
            seat_map = None
            for selector in seat_selectors:
                try:
                    seat_map = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if seat_map:
                        break
                except:
                    continue
            
            if seat_map:
                # 尋找可用座位
                available_seats = self.driver.find_elements(By.CSS_SELECTOR, ".seat-available, .available-seat, [class*='available']")
                
                seat_count = Config.SEAT_PREFERENCES['seat_count']
                selected_seats = []
                
                for i, seat in enumerate(available_seats):
                    if i >= seat_count:
                        break
                    
                    try:
                        seat.click()
                        selected_seats.append(f"座位{i+1}")
                        time.sleep(0.5)
                    except:
                        continue
                
                if selected_seats:
                    self.logger.info(f"選擇了 {len(selected_seats)} 個座位: {selected_seats}")
                    return True
                else:
                    self.logger.error("無法選擇座位")
                    return False
            else:
                self.logger.warning("找不到座位選擇器")
                return True  # 繼續流程
                
        except Exception as e:
            self.logger.error(f"選擇座位失敗: {str(e)}")
            return False
    
    def fill_personal_info(self):
        """填寫個人資訊"""
        try:
            self.logger.info("正在填寫個人資訊...")
            
            # 尋找個人資訊表單
            form_selectors = [
                "form[name*='personal']",
                "form[id*='personal']",
                ".personal-form",
                ".user-info-form"
            ]
            
            form = None
            for selector in form_selectors:
                try:
                    form = self.driver.find_element(By.CSS_SELECTOR, selector)
                    if form:
                        break
                except:
                    continue
            
            if form:
                # 填寫姓名
                name_inputs = form.find_elements(By.CSS_SELECTOR, "input[name*='name'], input[id*='name']")
                if name_inputs:
                    name_inputs[0].clear()
                    name_inputs[0].send_keys(Config.USER_INFO['name'])
                
                # 填寫電話
                phone_inputs = form.find_elements(By.CSS_SELECTOR, "input[name*='phone'], input[id*='phone']")
                if phone_inputs:
                    phone_inputs[0].clear()
                    phone_inputs[0].send_keys(Config.USER_INFO['phone'])
                
                # 填寫信箱
                email_inputs = form.find_elements(By.CSS_SELECTOR, "input[name*='email'], input[id*='email']")
                if email_inputs:
                    email_inputs[0].clear()
                    email_inputs[0].send_keys(Config.USER_INFO['email'])
                
                self.logger.info("個人資訊填寫完成")
            else:
                self.logger.warning("找不到個人資訊表單")
            
            return True
            
        except Exception as e:
            self.logger.error(f"填寫個人資訊失敗: {str(e)}")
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
            if not self.select_cinema():
                return False
            
            # 選擇電影
            if not self.select_movie():
                self.logger.warning("電影選擇失敗，繼續嘗試其他步驟")
            
            # 選擇日期和時間
            if not self.select_date_and_time():
                self.logger.warning("日期時間選擇失敗，繼續嘗試其他步驟")
            
            # 選擇座位
            if not self.select_seats():
                self.logger.warning("座位選擇失敗，繼續嘗試其他步驟")
            
            # 填寫個人資訊
            if not self.fill_personal_info():
                self.logger.warning("個人資訊填寫失敗")
            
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
