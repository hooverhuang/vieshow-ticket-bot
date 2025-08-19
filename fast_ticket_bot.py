#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
快速版威秀電影搶票機器人
優化速度，減少等待時間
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
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

from config import Config

class FastVieshowTicketBot:
    """快速版威秀電影搶票機器人"""
    
    def __init__(self):
        self.driver = None
        self.wait = None
        self.logger = logging.getLogger(__name__)
        self.ua = UserAgent()
        
    def setup_driver(self):
        """設定瀏覽器驅動程式 - 優化速度"""
        try:
            chrome_options = Options()
            
            # 設定 User-Agent
            chrome_options.add_argument(f'--user-agent={self.ua.random}')
            
            # 瀏覽器選項 - 優化速度
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('--ignore-certificate-errors')
            chrome_options.add_argument('--ignore-ssl-errors')
            chrome_options.add_argument('--disable-images')  # 禁用圖片載入
            chrome_options.add_argument('--disable-plugins')
            chrome_options.add_argument('--disable-extensions')
            chrome_options.add_argument('--disable-web-security')
            chrome_options.add_argument('--disable-features=VizDisplayCompositor')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            
            if Config.HEADLESS:
                chrome_options.add_argument('--headless')
            
            # 自動下載並設定 ChromeDriver
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # 設定等待時間 - 縮短等待時間
            self.wait = WebDriverWait(self.driver, 8)  # 從15秒縮短到8秒
            
            # 隱藏自動化特徵
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            self.logger.info("快速版瀏覽器驅動程式設定完成")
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
            time.sleep(2)  # 從5秒縮短到2秒
            
            self.logger.info(f"成功進入訂票頁面: {self.driver.title}")
            return True
            
        except Exception as e:
            self.logger.error(f"導航到訂票頁面失敗: {str(e)}")
            return False
    
    def safe_select_cinema(self, max_retries=2):  # 從3次縮短到2次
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
                    time.sleep(1.5)  # 從3秒縮短到1.5秒
                    return True
                else:
                    self.logger.error(f"找不到影城: {Config.CINEMA_LOCATION}")
                    return False
                    
            except StaleElementReferenceException:
                self.logger.warning(f"元素已過期，重新嘗試... (嘗試 {attempt + 1}/{max_retries})")
                time.sleep(1)  # 從2秒縮短到1秒
                continue
            except Exception as e:
                self.logger.error(f"選擇影城失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(1)  # 從2秒縮短到1秒
                    continue
                return False
        
        return False
    
    def wait_for_movie_list(self, max_retries=5):  # 從10次縮短到5次
        """等待電影列表載入"""
        for attempt in range(max_retries):
            try:
                self.logger.info(f"等待電影列表載入... (嘗試 {attempt + 1}/{max_retries})")
                
                # 等待電影列表容器出現
                movie_list_box = self.wait.until(
                    EC.presence_of_element_located((By.ID, "movieListBox1"))
                )
                
                # 檢查電影列表容器是否可見
                if movie_list_box.get_attribute("class") and "hidden" in movie_list_box.get_attribute("class"):
                    self.logger.info("電影列表容器存在但被隱藏，等待顯示...")
                    time.sleep(1)  # 從2秒縮短到1秒
                    continue
                
                # 等待電影列表項目載入
                time.sleep(1.5)  # 從3秒縮短到1.5秒
                
                # 檢查是否有電影
                movie_items = self.driver.find_elements(By.CSS_SELECTOR, ".movieList li")
                
                if movie_items:
                    self.logger.info(f"找到 {len(movie_items)} 部電影")
                    # 顯示所有電影名稱
                    for i, movie in enumerate(movie_items):
                        try:
                            movie_text = movie.text.strip()
                            if movie_text:
                                self.logger.info(f"  電影 {i+1}: {movie_text[:100]}...")
                        except:
                            pass
                    return True
                else:
                    self.logger.warning("電影列表為空，繼續等待...")
                    time.sleep(1.5)  # 從3秒縮短到1.5秒
                    continue
                    
            except TimeoutException:
                self.logger.warning(f"等待電影列表超時，重新嘗試... (嘗試 {attempt + 1}/{max_retries})")
                time.sleep(1.5)  # 從3秒縮短到1.5秒
                continue
            except Exception as e:
                self.logger.error(f"等待電影列表失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(1.5)  # 從3秒縮短到1.5秒
                    continue
                return False
        
        return False
    
    def select_movie(self, max_retries=2):  # 從3次縮短到2次
        """選擇電影"""
        for attempt in range(max_retries):
            try:
                self.logger.info(f"正在選擇電影: {Config.MOVIE_TITLE} (嘗試 {attempt + 1}/{max_retries})")
                
                # 等待電影列表載入
                if not self.wait_for_movie_list():
                    self.logger.error("電影列表載入失敗")
                    return False
                
                # 重新獲取電影項目（避免 stale element）
                movie_items = self.driver.find_elements(By.CSS_SELECTOR, ".movieList li")
                
                if not movie_items:
                    self.logger.error("電影列表為空，無法選擇電影")
                    return False
                
                target_movie = None
                for movie in movie_items:
                    try:
                        movie_text = movie.text.strip()
                        
                        # 檢查是否包含目標電影名稱
                        if Config.MOVIE_TITLE.lower() in movie_text.lower():
                            target_movie = movie
                            self.logger.info(f"找到目標電影: {movie_text[:100]}...")
                            break
                    except:
                        continue
                
                if target_movie:
                    # 點擊電影
                    target_movie.click()
                    self.logger.info("電影選擇成功")
                    
                    # 等待頁面更新
                    time.sleep(2.5)  # 從5秒縮短到2.5秒
                    return True
                else:
                    self.logger.error(f"找不到電影: {Config.MOVIE_TITLE}")
                    self.logger.info("請檢查電影名稱是否正確，或嘗試使用部分名稱")
                    return False
                    
            except StaleElementReferenceException:
                self.logger.warning(f"元素已過期，重新嘗試... (嘗試 {attempt + 1}/{max_retries})")
                time.sleep(1)  # 從2秒縮短到1秒
                continue
            except Exception as e:
                self.logger.error(f"選擇電影失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(1)  # 從2秒縮短到1秒
                    continue
                return False
        
        return False
    
    def select_show_time_by_text(self, max_retries=3):  # 從5次縮短到3次
        """透過時間文字點擊場次，例如 20:55，通常是 a 或 button 元素"""
        for attempt in range(max_retries):
            try:
                self.logger.info(f"透過時間文字尋找場次: {Config.SHOW_TIME} (嘗試 {attempt + 1}/{max_retries})")
                # 嘗試直接找包含時間的 a/button/span
                xpath_candidates = [
                    f"//a[contains(normalize-space(.), '{Config.SHOW_TIME}')]",
                    f"//button[contains(normalize-space(.), '{Config.SHOW_TIME}')]",
                    f"//span[contains(normalize-space(.), '{Config.SHOW_TIME}')]/ancestor::a[1]",
                    f"//div[contains(@class,'session') or contains(@class,'time')]//a[contains(., '{Config.SHOW_TIME}')]",
                ]
                link = None
                for xp in xpath_candidates:
                    els = self.driver.find_elements(By.XPATH, xp)
                    if els:
                        link = els[0]
                        self.logger.info(f"找到場次連結，XPath: {xp}")
                        break
                if link:
                    self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", link)
                    time.sleep(0.2)  # 從0.3秒縮短到0.2秒
                    self.driver.execute_script("arguments[0].click();", link)
                    self.logger.info("已點擊場次連結")
                    time.sleep(1.5)  # 從3秒縮短到1.5秒
                    return True
                else:
                    self.logger.warning("找不到包含時間文字的場次連結，稍後重試...")
                    time.sleep(1)  # 從1.5秒縮短到1秒
                    continue
            except Exception as e:
                self.logger.warning(f"點擊場次失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(1)  # 從1.5秒縮短到1秒
                    continue
                return False
        return False
    
    def select_date_and_time(self, max_retries=2):  # 從3次縮短到2次
        """選擇日期和時間：先嘗試下拉選單，失敗則用文字連結點擊時間"""
        for attempt in range(max_retries):
            try:
                self.logger.info(f"正在選擇日期和時間... (嘗試 {attempt + 1}/{max_retries})")
                # 等待頁面載入
                time.sleep(1)  # 從2秒縮短到1秒
                # 先嘗試下拉選單（若不存在就跳過）
                date_element = None
                for selector in [
                    "select[name*='date']","select[id*='date']",".date-select","[class*='date']",
                    "select[name*='Date']","select[id*='Date']"
                ]:
                    try:
                        found = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if found:
                            date_element = found[0]
                            self.logger.info(f"找到日期選擇器: {selector}")
                            break
                    except:
                        pass
                if date_element:
                    select = Select(date_element)
                    for option in select.options:
                        if Config.SHOW_DATE in option.text or option.get_attribute('value') == Config.SHOW_DATE:
                            select.select_by_visible_text(option.text)
                            self.logger.info(f"選擇日期: {option.text}")
                            time.sleep(0.8)  # 從1.5秒縮短到0.8秒
                            break
                # 再嘗試時間下拉；若沒有，下方以文字連結點擊
                time_element = None
                for selector in [
                    "select[name*='time']","select[name*='Time']","select[name*='session']","select[name*='Session']",
                    "select[id*='time']","select[id*='Time']","select[id*='session']","select[id*='Session']"
                ]:
                    try:
                        found = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if found:
                            time_element = found[0]
                            self.logger.info(f"找到時間選擇器: {selector}")
                            break
                    except:
                        pass
                if time_element:
                    select = Select(time_element)
                    chosen = False
                    for option in select.options:
                        if Config.SHOW_TIME in option.text:
                            select.select_by_visible_text(option.text)
                            self.logger.info(f"選擇時間: {option.text}")
                            time.sleep(0.8)  # 從1.5秒縮短到0.8秒
                            chosen = True
                            break
                    if chosen:
                        return True
                # 沒有下拉選單，改以文字連結點擊
                if self.select_show_time_by_text():
                    return True
                self.logger.warning("本輪未能選擇時間，重試...")
            except Exception as e:
                self.logger.error(f"選擇日期和時間失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(0.8)  # 從1.5秒縮短到0.8秒
                    continue
                return False
        return False
    
    def wait_for_booking_page(self, max_retries=3):  # 從5次縮短到3次
        """等待進入訂票頁面"""
        for attempt in range(max_retries):
            try:
                self.logger.info(f"等待進入訂票頁面... (嘗試 {attempt + 1}/{max_retries})")
                
                # 檢查是否已經進入訂票頁面
                current_url = self.driver.current_url
                if "booking.aspx" in current_url:
                    self.logger.info(f"成功進入訂票頁面: {current_url}")
                    return True
                
                # 等待頁面跳轉
                time.sleep(1.5)  # 從3秒縮短到1.5秒
                
                # 再次檢查URL
                current_url = self.driver.current_url
                if "booking.aspx" in current_url:
                    self.logger.info(f"成功進入訂票頁面: {current_url}")
                    return True
                
                self.logger.warning("尚未進入訂票頁面，繼續等待...")
                time.sleep(1)  # 從2秒縮短到1秒
                
            except Exception as e:
                self.logger.error(f"等待訂票頁面失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(1)  # 從2秒縮短到1秒
                    continue
                return False
        
        return False
    
    def select_online_payment(self, max_retries=2):  # 從3次縮短到2次
        """在 booking.aspx 頁面選擇線上即時付款（含忙碌遮罩偵測、短輪詢、可配置參數），勾選同意並送出"""
        try:
            import time as _t

            def doc_ready(driver) -> bool:
                try:
                    return driver.execute_script("return document.readyState") == "complete"
                except Exception:
                    return False

            def is_busy_overlay_present() -> bool:
                try:
                    return bool(self.driver.execute_script(
                        """
                        const txt = (document.body && document.body.innerText) || '';
                        if (txt.includes('連線中，請稍候') || txt.includes('目前訂票系統較為繁忙')) return true;
                        const sel = ['#loading', '.loading', '.modal-backdrop', '.ui-blocker', '.spinner', '.overlay'];
                        for (const s of sel) {
                            const el = document.querySelector(s);
                            if (el) {
                                const style = window.getComputedStyle(el);
                                if (style && style.display !== 'none' && style.visibility !== 'hidden' && style.opacity !== '0') return true;
                            }
                        }
                        return false;
                        """))
                except Exception:
                    return False

            # 可配置參數
            busy_max = getattr(Config, 'BOOKING_BUSY_MAX_WAIT_SEC', 2.0)
            poll = getattr(Config, 'BOOKING_BUSY_POLL_INTERVAL_SEC', 0.1)
            enable_redirect = getattr(Config, 'BOOKING_ENABLE_DIRECT_REDIRECT', True)

            # 極短等 DOM ready
            for _ in range(30):
                if doc_ready(self.driver):
                    break
                _t.sleep(0.05)

            # 快速尋找並點擊「線上即時付款」，同時避開忙碌遮罩
            payment_locators = [
                (By.XPATH, "//a[@href='#bookNormal']"),
                (By.XPATH, "//*[contains(normalize-space(.),'線上即時付款')]/ancestor::a[1]"),
            ]
            clicked = False
            deadline = _t.time() + busy_max
            seen_busy = False
            while _t.time() < deadline:
                if is_busy_overlay_present():
                    if not seen_busy:
                        self.logger.info("偵測到『連線中/繁忙』遮罩，短暫等待中...")
                        seen_busy = True
                    _t.sleep(poll)
                    continue
                try:
                    el = None
                    for by, xp in payment_locators:
                        found = self.driver.find_elements(by, xp)
                        if found:
                            el = found[0]
                            break
                    if el is None:
                        ok = self.driver.execute_script(
                            """
                            const a = document.querySelector("a[href='#bookNormal']") || Array.from(document.querySelectorAll('a')).find(x => x.textContent && x.textContent.includes('線上即時付款'));
                            if (a) { a.scrollIntoView({block:'center'}); a.click(); return true; }
                            return false;
                            """
                        )
                        if ok:
                            clicked = True
                            break
                    else:
                        try:
                            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                        except Exception:
                            pass
                        self.driver.execute_script("arguments[0].click();", el)
                        clicked = True
                        break
                except Exception:
                    _t.sleep(poll)

            # 確保 bookNormal 區塊可見
            try:
                self.driver.execute_script(
                    """
                    const bn = document.getElementById('bookNormal');
                    if (bn) { bn.classList.remove('hidden'); bn.style.display = 'block'; }
                    const acc = document.querySelector("a[href='#bookNormal']");
                    if (acc && bn && !bn.classList.contains('in')) { try { acc.click(); } catch (e) {} }
                    """
                )
            except Exception:
                pass

            # 勾選同意
            agree = None
            for xp in ["//div[@id='bookNormal']//input[@name='agree']","//input[@name='agree']","//*[@id='form-validation-field-0']"]:
                els = self.driver.find_elements(By.XPATH, xp)
                if els:
                    agree = els[0]
                    break
            if agree:
                try:
                    self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", agree)
                except Exception:
                    pass
                try:
                    if hasattr(agree, 'is_selected') and not agree.is_selected():
                        agree.click()
                    else:
                        self.driver.execute_script("arguments[0].click();", agree)
                    self.logger.info("已勾選同意條款")
                except Exception:
                    pass

            # 直接導向銷售站（若可行）
            if enable_redirect:
                try:
                    cinemacode = self.driver.execute_script("return (document.querySelector('input[name=cinemacode]')||{}).value || (new URLSearchParams(location.search)).get('cinemacode') || '';")
                    session_id = self.driver.execute_script("return (document.querySelector('input[name=txtSessionId]')||{}).value || (new URLSearchParams(location.search)).get('txtSessionId') || '';")
                    if cinemacode and session_id:
                        url = f"https://sales.vscinemas.com.tw/VieShowTicketT2/?agree=on&cinemacode={cinemacode}&txtSessionId={session_id}"
                        self.driver.get(url)
                        self.logger.info(f"已直接導向銷售站: {url}")
                        return True
                except Exception:
                    pass

            # 後備：點擊提交
            submit_btn = None
            for xp in ["//div[@id='bookNormal']//input[@type='submit']","//input[@type='submit' and contains(@value,'前往訂票')]"]:
                els = self.driver.find_elements(By.XPATH, xp)
                if els:
                    submit_btn = els[0]
                    break
            if submit_btn:
                try:
                    self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", submit_btn)
                except Exception:
                    pass
                self.driver.execute_script("arguments[0].click();", submit_btn)
                self.logger.info("已點擊前往訂票提交")
                return True

            self.logger.warning("找不到提交按鈕或未能點擊，將依據重試設定再試一次")
            return False
        except Exception as e:
            self.logger.error(f"選擇線上即時付款失敗: {str(e)}")
            return False
    
    def wait_for_sales_site(self, max_retries=5):  # 從10次縮短到5次
        """等待跳轉到 sales 子站 VieShowTicketT2"""
        for attempt in range(max_retries):
            try:
                current_url = self.driver.current_url
                self.logger.info(f"等待 sales 子站... (嘗試 {attempt + 1}/{max_retries}) URL={current_url}")
                if "sales.vscinemas.com.tw" in current_url and "/VieShowTicketT2" in current_url:
                    self.logger.info("已進入 VieShowTicketT2")
                    time.sleep(1)  # 從2秒縮短到1秒
                    return True
                time.sleep(1)  # 從2秒縮短到1秒
            except Exception as e:
                self.logger.warning(f"檢查 sales 子站時發生錯誤: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(0.8)  # 從1.5秒縮短到0.8秒
                    continue
                return False
        return False
    
    def select_tickets_and_continue(self, ticket_keywords=None, quantity=None, max_retries=2):  # 從4次縮短到2次
        """在 sales 子站選擇票種與數量後按繼續
        ticket_keywords: 票種關鍵字清單，預設 ['一般','全票','GENERAL']
        quantity: 張數，預設 Config.SEAT_PREFERENCES['seat_count']
        """
        if ticket_keywords is None:
            ticket_keywords = ["一般", "全票", "GENERAL"]
        if quantity is None:
            quantity = int(Config.SEAT_PREFERENCES.get('seat_count', 2))

        for attempt in range(max_retries):
            try:
                self.logger.info(f"選擇票種與張數... (嘗試 {attempt + 1}/{max_retries}) 目標張數={quantity}")
                time.sleep(1)  # 從2秒縮短到1秒

                # 1) 優先使用使用者提供的精準定位
                try:
                    # 若 #collapse-3 是收合的，點擊對應的切換連結展開
                    panel = None
                    try:
                        panel = self.driver.find_element(By.ID, "collapse-3")
                    except:
                        panel = None
                    if panel:
                        classes = panel.get_attribute('class') or ''
                        if 'in' not in classes and 'show' not in classes:
                            togglers = self.driver.find_elements(By.XPATH, "//a[contains(@href,'#collapse-3')] | //button[contains(@data-target,'#collapse-3')]")
                            if togglers:
                                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", togglers[0])
                                time.sleep(0.1)  # 從0.2秒縮短到0.1秒
                                self.driver.execute_script("arguments[0].click();", togglers[0])
                                self.logger.info("已嘗試展開 #collapse-3")
                                time.sleep(0.4)  # 從0.8秒縮短到0.4秒
                    
                    # 找到特定 id 的數量控制（可能有多個同 id，仍以 find_elements 取第一個可設置者）
                    qty_controls = self.driver.find_elements(By.XPATH, "//*[@id='HO000000010063']")
                    if qty_controls:
                        control = qty_controls[0]
                        tag = control.tag_name.lower()
                        if tag == 'select':
                            sel = Select(control)
                            chosen = False
                            for opt in sel.options:
                                txt = opt.text.strip()
                                if txt.isdigit() and int(txt) == quantity:
                                    sel.select_by_visible_text(txt)
                                    chosen = True
                                    self.logger.info(f"(精準) 已選擇 {quantity} 張 via select#HO000000010063")
                                    break
                            if not chosen and sel.options:
                                # 後備：選最接近的不超過 quantity 的值
                                nums = []
                                for o in sel.options:
                                    t = o.text.strip()
                                    if t.isdigit():
                                        nums.append(int(t))
                                if nums:
                                    pick = max([n for n in nums if n <= quantity] or [min(nums)])
                                    sel.select_by_visible_text(str(pick))
                                    self.logger.info(f"(精準) 選擇最接近值 {pick} 張 via select#HO000000010063")
                        elif tag == 'input':
                            itype = (control.get_attribute('type') or '').lower()
                            if itype == 'number' or itype == 'text':
                                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", control)
                                self.driver.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));", control, str(quantity))
                                self.logger.info(f"(精準) 已設置輸入數量為 {quantity} (id=HO000000010063)")
                        else:
                            self.logger.info("(精準) 發現控制元件非 select/input，略過改用通用邏輯")
                        
                        # 嘗試點擊『繼續』
                        nxt = None
                        try:
                            nxt = self.driver.find_element(By.ID, 'btnDoNext')
                        except:
                            nxt = None
                        if nxt:
                            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", nxt)
                            time.sleep(0.1)  # 從0.2秒縮短到0.1秒
                            self.driver.execute_script("arguments[0].click();", nxt)
                            self.logger.info("(精準) 已點擊 繼續 (btnDoNext)")
                            time.sleep(0.8)  # 從1.5秒縮短到0.8秒
                            return True
                        else:
                            self.logger.info("(精準) 找不到 繼續 按鈕 (btnDoNext)，改用通用邏輯")
                    else:
                        self.logger.info("(精準) 找不到 id=HO000000010063，改用通用邏輯")
                except Exception as e:
                    self.logger.info(f"(精準) 定位票種控制時例外，改用通用邏輯: {str(e)}")

                # 2) 通用邏輯：根據提供的 HTML 結構，尋找包含 spName 的票種容器
                target_container = None
                for keyword in ticket_keywords:
                    xpath_spans = f"//span[@class='spName' and contains(text(),'{keyword}')]"
                    spans = self.driver.find_elements(By.XPATH, xpath_spans)
                    if spans:
                        span = spans[0]
                        container = span.find_element(By.XPATH, "./ancestor::div[contains(@class,'col-') or contains(@class,'ticket') or contains(@class,'row')][1]")
                        target_container = container
                        self.logger.info(f"找到票種容器: {keyword}")
                        break
                if not target_container:
                    for keyword in ticket_keywords:
                        xpath_containers = [
                            f"//div[contains(@class,'col-') and .//span[contains(text(),'{keyword}')]]",
                            f"//div[contains(@class,'ticket') and .//span[contains(text(),'{keyword}')]]",
                            f"//div[.//span[@class='spName' and contains(text(),'{keyword}')]]",
                        ]
                        for xp in xpath_containers:
                            containers = self.driver.find_elements(By.XPATH, xp)
                            if containers:
                                target_container = containers[0]
                                self.logger.info(f"找到票種容器 (方法2): {keyword}")
                                break
                        if target_container:
                            break
                if not target_container:
                    self.logger.warning(f"找不到包含 {ticket_keywords} 的票種容器，稍後重試...")
                    time.sleep(0.8)  # 從1.5秒縮短到0.8秒
                    continue

                # 在找到的容器中尋找數量選擇器
                qty_selectors = [
                    ".//select[contains(@name,'qty') or contains(@id,'qty') or contains(@class,'qty')]",
                    ".//select[contains(@name,'quantity') or contains(@id,'quantity')]",
                    ".//select[contains(@name,'ticket') or contains(@id,'ticket')]",
                    ".//select",
                ]
                qty_select = None
                for selector in qty_selectors:
                    selects = target_container.find_elements(By.XPATH, selector)
                    if selects:
                        qty_select = selects[0]
                        self.logger.info(f"找到數量選擇器: {selector}")
                        break
                if qty_select:
                    select = Select(qty_select)
                    chosen = False
                    for option in select.options:
                        opt_text = option.text.strip()
                        if opt_text.isdigit() and int(opt_text) == quantity:
                            select.select_by_visible_text(opt_text)
                            chosen = True
                            self.logger.info(f"已選擇 {quantity} 張")
                            break
                    if not chosen:
                        numeric_options = []
                        for option in select.options:
                            try:
                                numeric_options.append(int(option.text.strip()))
                            except:
                                continue
                        if numeric_options:
                            valid_options = [n for n in numeric_options if n <= quantity]
                            if valid_options:
                                pick = max(valid_options)
                            else:
                                pick = min(numeric_options)
                            select.select_by_visible_text(str(pick))
                            self.logger.info(f"選擇最接近的數量: {pick} 張")
                    time.sleep(0.3)  # 從0.5秒縮短到0.3秒
                else:
                    qty_input = None
                    input_selectors = [
                        ".//input[@type='number']",
                        ".//input[contains(@name,'qty') or contains(@id,'qty')]",
                        ".//input[contains(@name,'quantity') or contains(@id,'quantity')]",
                    ]
                    for selector in input_selectors:
                        inputs = target_container.find_elements(By.XPATH, selector)
                        if inputs:
                            qty_input = inputs[0]
                            break
                    if qty_input:
                        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", qty_input)
                        self.driver.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));", qty_input, str(quantity))
                        self.logger.info(f"已設定數量輸入為 {quantity}")
                        time.sleep(0.3)  # 從0.5秒縮短到0.3秒
                    else:
                        self.logger.warning("找不到數量選擇器或輸入框")

                continue_clicked = False
                continue_selectors = [
                    "//button[contains(.,'繼續') or contains(.,'下一步') or contains(.,'Continue') or contains(.,'Next')]",
                    "//a[contains(.,'繼續') or contains(.,'下一步') or contains(.,'Continue') or contains(.,'Next')]",
                    "//input[@type='submit' and (contains(@value,'繼續') or contains(@value,'下一步') or contains(@value,'Continue') or contains(@value,'Next'))]",
                    "//button[contains(@class,'btn') and (contains(.,'繼續') or contains(.,'下一步'))]",
                    "//*[@id='btnDoNext']",
                ]
                for selector in continue_selectors:
                    btns = self.driver.find_elements(By.XPATH, selector)
                    if btns:
                        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btns[0])
                        time.sleep(0.1)  # 從0.2秒縮短到0.1秒
                        self.driver.execute_script("arguments[0].click();", btns[0])
                        continue_clicked = True
                        self.logger.info("已點擊『繼續/下一步』按鈕")
                        time.sleep(1)  # 從2秒縮短到1秒
                        break
                if not continue_clicked:
                    self.logger.warning("找不到『繼續/下一步』按鈕，稍後重試...")
                    time.sleep(0.8)  # 從1.5秒縮短到0.8秒
                    continue

                return True
            except Exception as e:
                self.logger.error(f"選擇票種與繼續失敗: {str(e)}")
                if attempt < max_retries - 1:
                    time.sleep(0.8)  # 從1.5秒縮短到0.8秒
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
            if not self.select_movie():
                self.logger.warning("電影選擇失敗，繼續嘗試其他步驟")
            
            # 關鍵：選擇時間，必要時以文字連結點擊
            if not self.select_date_and_time():
                self.logger.warning("日期時間選擇失敗，繼續嘗試其他步驟")
            
            # 等待 booking 頁
            if not self.wait_for_booking_page():
                self.logger.warning("未進入訂票頁面，繼續嘗試其他步驟")
            
            # 選擇線上即時付款
            if not self.select_online_payment():
                self.logger.warning("線上即時付款選擇失敗，繼續嘗試其他步驟")
            
            # 等待跳轉到 sales 子站
            if not self.wait_for_sales_site():
                self.logger.warning("未跳轉至 sales 子站，流程可能被擋")
            else:
                # 在 sales 子站選擇一般票種張數並繼續
                if not self.select_tickets_and_continue():
                    self.logger.warning("票種選擇或繼續按鈕操作失敗")
            
            # 儲存頁面截圖和原始碼
            self.driver.save_screenshot("vieshow_final_page.png")
            with open("vieshow_final_page.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            
            self.logger.info("快速版搶票流程完成，已儲存頁面截圖和原始碼")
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
