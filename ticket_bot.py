#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威秀電影搶票機器人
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
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

from config import Config

class VieshowTicketBot:
    """威秀電影搶票機器人"""
    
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
            
            # 其他瀏覽器選項
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            if Config.HEADLESS:
                chrome_options.add_argument('--headless')
            
            # 自動下載並設定 ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # 設定等待時間
            self.wait = WebDriverWait(self.driver, 10)
            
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
            self.driver.get(Config.VIESHOW_TICKET_URL)
            
            # 等待頁面載入
            self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            
            self.logger.info("成功進入訂票頁面")
            return True
            
        except Exception as e:
            self.logger.error(f"導航到訂票頁面失敗: {str(e)}")
            return False
    
    def select_movie(self):
        """選擇電影"""
        try:
            self.logger.info(f"正在選擇電影: {Config.MOVIE_TITLE}")
            
            # 等待電影列表載入
            movie_elements = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".movie-item"))
            )
            
            # 尋找目標電影
            target_movie = None
            for movie in movie_elements:
                title = movie.find_element(By.CSS_SELECTOR, ".movie-title").text
                if Config.MOVIE_TITLE.lower() in title.lower():
                    target_movie = movie
                    break
            
            if target_movie:
                target_movie.click()
                self.logger.info("電影選擇成功")
                return True
            else:
                self.logger.error(f"找不到電影: {Config.MOVIE_TITLE}")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇電影失敗: {str(e)}")
            return False
    
    def select_cinema_and_date(self):
        """選擇影城和日期"""
        try:
            self.logger.info(f"正在選擇影城: {Config.CINEMA_LOCATION}")
            
            # 選擇影城
            cinema_elements = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".cinema-item"))
            )
            
            target_cinema = None
            for cinema in cinema_elements:
                location = cinema.find_element(By.CSS_SELECTOR, ".cinema-name").text
                if Config.CINEMA_LOCATION.lower() in location.lower():
                    target_cinema = cinema
                    break
            
            if target_cinema:
                target_cinema.click()
            else:
                self.logger.error(f"找不到影城: {Config.CINEMA_LOCATION}")
                return False
            
            # 選擇日期
            self.logger.info(f"正在選擇日期: {Config.SHOW_DATE}")
            date_elements = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".date-item"))
            )
            
            target_date = None
            for date_elem in date_elements:
                date_text = date_elem.get_attribute("data-date")
                if date_text == Config.SHOW_DATE:
                    target_date = date_elem
                    break
            
            if target_date:
                target_date.click()
                self.logger.info("日期選擇成功")
                return True
            else:
                self.logger.error(f"找不到日期: {Config.SHOW_DATE}")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇影城和日期失敗: {str(e)}")
            return False
    
    def select_show_time(self):
        """選擇放映時間"""
        try:
            self.logger.info(f"正在選擇放映時間: {Config.SHOW_TIME}")
            
            # 等待放映時間列表載入
            time_elements = self.wait.until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".time-item"))
            )
            
            target_time = None
            for time_elem in time_elements:
                time_text = time_elem.text
                if Config.SHOW_TIME in time_text:
                    target_time = time_elem
                    break
            
            if target_time:
                target_time.click()
                self.logger.info("放映時間選擇成功")
                return True
            else:
                self.logger.error(f"找不到放映時間: {Config.SHOW_TIME}")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇放映時間失敗: {str(e)}")
            return False
    
    def select_seats(self):
        """選擇座位"""
        try:
            self.logger.info("正在選擇座位...")
            
            # 等待座位圖載入
            self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".seat-map")))
            
            # 根據偏好選擇座位
            seat_count = Config.SEAT_PREFERENCES['seat_count']
            selected_seats = []
            
            # 這裡需要根據實際的座位選擇邏輯來實現
            # 目前是簡化版本
            seat_elements = self.driver.find_elements(By.CSS_SELECTOR, ".seat-available")
            
            for i, seat in enumerate(seat_elements):
                if i >= seat_count:
                    break
                seat.click()
                selected_seats.append(seat.get_attribute("data-seat"))
                time.sleep(0.5)
            
            if len(selected_seats) == seat_count:
                self.logger.info(f"座位選擇成功: {selected_seats}")
                return True
            else:
                self.logger.error(f"座位選擇失敗，只選到 {len(selected_seats)} 個座位")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇座位失敗: {str(e)}")
            return False
    
    def fill_personal_info(self):
        """填寫個人資訊"""
        try:
            self.logger.info("正在填寫個人資訊...")
            
            # 填寫姓名
            name_input = self.wait.until(
                EC.presence_of_element_located((By.NAME, "name"))
            )
            name_input.clear()
            name_input.send_keys(Config.USER_INFO['name'])
            
            # 填寫電話
            phone_input = self.driver.find_element(By.NAME, "phone")
            phone_input.clear()
            phone_input.send_keys(Config.USER_INFO['phone'])
            
            # 填寫信箱
            email_input = self.driver.find_element(By.NAME, "email")
            email_input.clear()
            email_input.send_keys(Config.USER_INFO['email'])
            
            self.logger.info("個人資訊填寫完成")
            return True
            
        except Exception as e:
            self.logger.error(f"填寫個人資訊失敗: {str(e)}")
            return False
    
    def confirm_booking(self):
        """確認訂票"""
        try:
            self.logger.info("正在確認訂票...")
            
            # 點擊確認按鈕
            confirm_button = self.wait.until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".confirm-button"))
            )
            confirm_button.click()
            
            # 等待訂票結果
            result_element = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".booking-result"))
            )
            
            if "成功" in result_element.text:
                self.logger.info("訂票確認成功")
                return True
            else:
                self.logger.error("訂票確認失敗")
                return False
                
        except Exception as e:
            self.logger.error(f"確認訂票失敗: {str(e)}")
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
            
            # 選擇電影
            if not self.select_movie():
                return False
            
            # 選擇影城和日期
            if not self.select_cinema_and_date():
                return False
            
            # 選擇放映時間
            if not self.select_show_time():
                return False
            
            # 選擇座位
            if not self.select_seats():
                return False
            
            # 填寫個人資訊
            if not self.fill_personal_info():
                return False
            
            # 確認訂票
            if not self.confirm_booking():
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"搶票流程失敗: {str(e)}")
            return False
        finally:
            if self.driver:
                self.driver.quit()
    
    def __del__(self):
        """解構函數，確保瀏覽器關閉"""
        if hasattr(self, 'driver') and self.driver:
            self.driver.quit()
