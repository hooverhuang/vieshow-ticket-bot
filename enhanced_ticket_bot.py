#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增強版威秀電影搶票機器人
包含完整的電影票選擇功能
"""

import logging
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, StaleElementReferenceException
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent
import config

class EnhancedVieshowTicketBot:
    def __init__(self):
        self.driver = None
        self.logger = logging.getLogger(__name__)
        self.ua = UserAgent()
    
    def setup_driver(self):
        """設置 Chrome WebDriver，改為穩定顯性等待"""
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--disable-extensions')
        chrome_options.add_argument('--disable-plugins')
        # 不能關掉 JS/CSS，否則頁面互動會失效
        # chrome_options.add_argument('--disable-images')
        # chrome_options.add_argument('--disable-javascript')
        # chrome_options.add_argument('--disable-css')
        # chrome_options.add_argument('--disable-web-security')
        chrome_options.add_argument('--ignore-certificate-errors')
        chrome_options.add_argument('--ignore-ssl-errors')
        chrome_options.add_argument('--ignore-certificate-errors-spki-list')
        chrome_options.add_argument('--ignore-ssl-errors-spki-list')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument(f'--user-agent={self.ua.random}')
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        # 啟用較穩定的等待：隱式 5s、顯性 20s
        self.driver.implicitly_wait(5)
        self.wait = WebDriverWait(self.driver, 20)
        self.logger.info("Chrome WebDriver 設置完成 (隱式5s/顯性20s)")
    
    def navigate_to_ticketing_page(self):
        """導航到訂票頁面"""
        try:
            self.driver.get(config.VIESHOW_URL)
            self.logger.info(f"已導航到: {config.VIESHOW_URL}")
            return True
        except Exception as e:
            self.logger.error(f"導航失敗: {str(e)}")
            return False
    
    def safe_select_cinema(self):
        """安全選擇影城"""
        try:
            def try_pick_in_current_context() -> bool:
                # 嘗試所有 select
                selects = self.driver.find_elements(By.TAG_NAME, 'select')
                for sel in selects:
                    try:
                        sel_obj = Select(sel)
                        for idx, opt in enumerate(sel_obj.options):
                            txt = (opt.text or '').strip()
                            if txt and config.CINEMA_LOCATION in txt:
                                self.driver.execute_script(
                                    "arguments[0].selectedIndex = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
                                    sel, idx
                                )
                                self.logger.info(f"已選擇影城(下拉): {txt}")
                                return True
                    except Exception:
                        continue

                # 以文字連結或含文字元素
                cinema_selectors = [
                    f"//a[contains(normalize-space(.),'{config.CINEMA_LOCATION}')]",
                    f"//option[contains(normalize-space(.),'{config.CINEMA_LOCATION}')]",
                    f"//span[contains(normalize-space(.),'{config.CINEMA_LOCATION}')]",
                    f"//*[contains(normalize-space(.),'{config.CINEMA_LOCATION}')][self::a or self::span or self::option]"
                ]
                for selector in cinema_selectors:
                    els = self.driver.find_elements(By.XPATH, selector)
                    if els:
                        self.driver.execute_script("arguments[0].click();", els[0])
                        self.logger.info(f"已選擇影城(文字): {config.CINEMA_LOCATION}")
                        return True
                return False

            # 先嘗試在主頁面
            if try_pick_in_current_context():
                return True

            # 再嘗試所有 iframe
            iframes = self.driver.find_elements(By.TAG_NAME, 'iframe')
            for iframe in iframes:
                try:
                    self.driver.switch_to.frame(iframe)
                    if try_pick_in_current_context():
                        self.driver.switch_to.default_content()
                        return True
                except Exception:
                    pass
                finally:
                    self.driver.switch_to.default_content()
            
            self.logger.error(f"找不到影城: {config.CINEMA_LOCATION}")
            return False
            
        except Exception as e:
            self.logger.error(f"選擇影城失敗: {str(e)}")
            return False
    
    def wait_for_movie_list(self):
        """等待電影列表載入 - 移除重試"""
        try:
            # 直接檢查電影列表
            movie_list = self.driver.find_elements(By.CLASS_NAME, "movieList")
            if movie_list:
                self.logger.info("電影列表已載入")
                return True
            else:
                self.logger.warning("電影列表為空")
                return False
        except Exception as e:
            self.logger.error(f"等待電影列表失敗: {str(e)}")
            return False
    
    def select_movie(self):
        """選擇電影 - 零等待，廣泛匹配並直接點擊可點擊元素"""
        try:
            title = config.MOVIE_TITLE or ""
            keywords = []
            if title:
                keywords.append(title)
                no_space = title.replace(" ", "")
                if no_space != title:
                    keywords.append(no_space)
                # 使用前6個字作為寬鬆匹配
                short = title[:6]
                if short and short not in keywords:
                    keywords.append(short)

            # 最佳化：先嘗試常見的 a/button 直接包含文字
            xpaths_templates = [
                "//a[contains(normalize-space(.), '{kw}')]",
                "//button[contains(normalize-space(.), '{kw}')]",
                "//div[contains(@class,'movie') or contains(@class,'film') or contains(@id,'movie') or contains(@id,'film')]//a[contains(normalize-space(.), '{kw}')]",
                "//li[.//a[contains(normalize-space(.), '{kw}')]]//a[contains(normalize-space(.), '{kw}')]",
                "//*[self::span or self::div][contains(normalize-space(.), '{kw}')]/ancestor::a[1]",
            ]

            for kw in keywords:
                for tpl in xpaths_templates:
                    xp = tpl.format(kw=kw)
                    els = self.driver.find_elements(By.XPATH, xp)
                    if els:
                        target = els[0]
                        try:
                            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", target)
                        except Exception:
                            pass
                        self.driver.execute_script("arguments[0].click();", target)
                        self.logger.info(f"已選擇電影 (關鍵字='{kw}')")
                        return True

            # 記錄頁面上可能的候選文字，方便除錯
            candidates = self.driver.find_elements(By.XPATH, "//a[normalize-space(string())!='']")
            sample = [c.text.strip()[:80] for c in candidates[:10]]
            self.logger.error(f"找不到電影: {config.MOVIE_TITLE}，候選樣本: {sample}")
            return False

        except Exception as e:
            self.logger.error(f"選擇電影失敗: {str(e)}")
            return False
    
    def select_date_and_time(self):
        """選擇日期和時間 - 平衡版本，快速但穩定"""
        try:
            import re  # 添加 re 模組導入
            self.logger.info("開始選擇日期和時間")
            
            # 先嘗試 movieDay 區塊（較新版本）- 使用 JavaScript 避免 stale element
            try:
                # 短等待確保頁面穩定
                time.sleep(0.3)
                
                # 使用 JavaScript 直接操作 DOM，避免 Selenium 元素引用問題
                movie_day_result = self.driver.execute_script("""
                    try {
                        const daySections = document.querySelectorAll('.movieDay');
                        if (!daySections || daySections.length === 0) {
                            return { success: false, reason: 'no_movie_day_sections' };
                        }
                        
                        const targetDate = arguments[0]; // config.SHOW_DATE
                        const preferredStart = arguments[1]; // PREFERRED_TIME_START
                        const preferredEnd = arguments[2]; // PREFERRED_TIME_END
                        const targetTime = arguments[3]; // SHOW_TIME
                        
                        console.log('Target date from config:', targetDate);
                        
                        // 正規化日期函數 - 修復邏輯
                        function normDate(dateStr) {
                            if (!dateStr) return '';
                            console.log('Normalizing date:', dateStr);
                            
                            // 移除星期資訊，如 (六)、(日) 等
                            const clean = dateStr.replace(/\\([^)]*\\)/g, '').trim();
                            console.log('After removing weekday:', clean);
                            
                            // 支援多種日期格式
                            let year, month, day;
                            
                            // 格式 1: 2025/08/19
                            const slashMatch = clean.match(/(\\d{4})\\/(\\d{1,2})\\/(\\d{1,2})/);
                            if (slashMatch) {
                                year = slashMatch[1];
                                month = slashMatch[2];
                                day = slashMatch[3];
                            } else {
                                // 格式 2: 2025-08-19
                                const dashMatch = clean.match(/(\\d{4})-(\\d{1,2})-(\\d{1,2})/);
                                if (dashMatch) {
                                    year = dashMatch[1];
                                    month = dashMatch[2];
                                    day = dashMatch[3];
                                } else {
                                    // 格式 3: 2025.08.19
                                    const dotMatch = clean.match(/(\\d{4})\\.(\\d{1,2})\\.(\\d{1,2})/);
                                    if (dotMatch) {
                                        year = dotMatch[1];
                                        month = dotMatch[2];
                                        day = dotMatch[3];
                                    }
                                }
                            }
                            
                            if (year && month && day) {
                                const normalized = year + String(parseInt(month)).padStart(2, '0') + String(parseInt(day)).padStart(2, '0');
                                console.log('Normalized result:', normalized);
                                return normalized;
                            }
                            
                            // 備用：提取所有數字
                            const nums = clean.match(/\\d+/g);
                            if (nums && nums.length >= 3) {
                                const result = nums[0] + String(parseInt(nums[1])).padStart(2, '0') + String(parseInt(nums[2])).padStart(2, '0');
                                console.log('Fallback normalized:', result);
                                return result;
                            }
                            
                            console.log('Failed to normalize date');
                            return '';
                        }
                        
                        const targetNorm = normDate(targetDate);
                        console.log('Target date normalized:', targetNorm);
                        
                        // 列出所有可用日期區塊
                        console.log('Available date blocks:');
                        for (let i = 0; i < daySections.length; i++) {
                            const day = daySections[i];
                            const h4 = day.querySelector('h4');
                            if (h4) {
                                const h4Text = h4.textContent.trim();
                                const h4Norm = normDate(h4Text);
                                console.log(`  Block ${i+1}: "${h4Text}" -> "${h4Norm}"`);
                            }
                        }
                        
                        for (let i = 0; i < daySections.length; i++) {
                            try {
                                const day = daySections[i];
                                const h4 = day.querySelector('h4');
                                if (!h4) continue;
                                
                                const h4Text = h4.textContent.trim();
                                const h4Norm = normDate(h4Text);
                                console.log('Checking date block', i+1, ':', h4Text, '->', h4Norm);
                                
                                // 嚴格匹配：必須完全相等
                                if (h4Norm !== targetNorm) {
                                    console.log('  Date mismatch, skipping');
                                    continue;
                                }
                                
                                console.log('  Date matched! Processing this block...');
                                
                                // 尋找場次連結
                                let links = day.querySelectorAll('ul.bookList li a[href*="booking.aspx"]');
                                if (links.length === 0) {
                                    links = day.querySelectorAll('a[href*="booking.aspx"]');
                                }
                                if (links.length === 0) {
                                    links = day.querySelectorAll('a');
                                }
                                
                                console.log('  Found', links.length, 'session links');
                                
                                if (links.length === 0) continue;
                                
                                // 提取時間函數
                                function extractTime(txt) {
                                    const match = txt.match(/(\\d{1,2}:\\d{2})/);
                                    return match ? match[1] : null;
                                }
                                
                                let chosen = null;
                                
                                // 優先選擇偏好時間區間
                                if (preferredStart && preferredEnd) {
                                    for (const link of links) {
                                        const time = extractTime(link.textContent.trim());
                                        if (time && preferredStart <= time && time <= preferredEnd) {
                                            chosen = link;
                                            console.log('Found preferred time session:', time);
                                            break;
                                        }
                                    }
                                }
                                
                                // 其次選擇目標時間
                                if (!chosen && targetTime) {
                                    for (const link of links) {
                                        if (link.textContent.trim() === targetTime) {
                                            chosen = link;
                                            break;
                                        }
                                    }
                                }
                                
                                // 最後選擇第一個可用
                                if (!chosen) {
                                    chosen = links[0];
                                }
                                
                                if (chosen) {
                                    console.log('Selected session:', chosen.textContent.trim());
                                    // 點擊場次
                                    chosen.scrollIntoView({block: 'center'});
                                    chosen.click();
                                    return {
                                        success: true,
                                        date: h4Text,
                                        time: chosen.textContent.trim(),
                                        method: 'movie_day_js'
                                    };
                                }
                            } catch (e) {
                                console.warn('Error processing date block', i+1, ':', e.message);
                                continue;
                            }
                        }
                        
                        return { success: false, reason: 'no_matching_sessions' };
                    } catch (e) {
                        return { success: false, reason: 'js_error', error: e.message };
                    }
                """, config.SHOW_DATE, getattr(config, 'PREFERRED_TIME_START', ''), getattr(config, 'PREFERRED_TIME_END', ''), config.SHOW_TIME)
                
                if movie_day_result and movie_day_result.get('success'):
                    self.logger.info(f"已透過 JavaScript movieDay 選擇日期與時間: {movie_day_result.get('date')} {movie_day_result.get('time')}")
                    time.sleep(0.5)
                    return True
                else:
                    self.logger.info(f"JavaScript movieDay 處理結果: {movie_day_result}")
                    
            except Exception as e:
                self.logger.warning(f"JavaScript movieDay 處理失敗: {str(e)}")

            # 如果 movieDay 失敗，嘗試下拉選單方式
            self.logger.info("嘗試使用下拉選單方式選擇日期和時間")
            
            # 選擇日期
            date_selected = False
            try:
                # 尋找日期選擇器
                date_selectors = [
                    "select[name*='date']", "select[id*='date']", ".date-select", "[class*='date']",
                    "select[name*='Date']", "select[id*='Date']", "#form-validation-field-1", "#form-validation-field-2"
                ]
                
                for selector in date_selectors:
                    try:
                        date_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if date_elements:
                            date_element = date_elements[0]
                            select = Select(date_element)
                            for option in select.options:
                                option_text = option.text.strip()
                                option_value = option.get_attribute('value') or ''
                                
                                # 移除星期資訊進行比較
                                clean_option_text = re.sub(r'\([^)]*\)', '', option_text).strip()
                                clean_show_date = re.sub(r'\([^)]*\)', '', config.SHOW_DATE).strip()
                                
                                if (clean_show_date in clean_option_text or 
                                    clean_show_date in option_value or
                                    config.SHOW_DATE in option_text or 
                                    config.SHOW_DATE in option_value):
                                    select.select_by_visible_text(option.text)
                                    self.logger.info(f"選擇日期: {option.text}")
                                    # 短等待確保選擇完成
                                    time.sleep(0.3)
                                    date_selected = True
                                    break
                            if date_selected:
                                break
                    except Exception:
                        continue
            except Exception as e:
                self.logger.warning(f"日期選擇失敗: {str(e)}")

            # 選擇時間
            time_selected = False
            try:
                # 尋找時間選擇器
                time_selectors = [
                    "select[name*='time']", "select[name*='Time']", "select[name*='session']", "select[name*='Session']",
                    "select[id*='time']", "select[id*='Time']", "select[id*='session']", "select[id*='Session']",
                    "#form-validation-field-3"
                ]
                
                for selector in time_selectors:
                    try:
                        time_elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if time_elements:
                            time_element = time_elements[0]
                            select = Select(time_element)
                            for option in select.options:
                                if config.SHOW_TIME in option.text:
                                    select.select_by_visible_text(option.text)
                                    self.logger.info(f"選擇時間: {option.text}")
                                    # 短等待確保選擇完成
                                    time.sleep(0.3)
                                    time_selected = True
                                    break
                            if time_selected:
                                break
                    except Exception:
                        continue
            except Exception as e:
                self.logger.warning(f"時間選擇失敗: {str(e)}")

            # 如果下拉選單都失敗，嘗試文字連結點擊
            if not time_selected:
                self.logger.info("嘗試透過文字連結點擊時間")
                if self.select_show_time_by_text():
                    time_selected = True

            if not time_selected:
                self.logger.error(f"無法選擇時間: {config.SHOW_TIME}")
                return False

            # 短等待確保所有選擇完成
            time.sleep(0.5)
            return True
            
        except Exception as e:
            self.logger.error(f"選擇日期和時間失敗: {str(e)}")
            return False

    def select_show_time_by_text(self):
        """透過時間文字點擊場次（強化版：多種場次格式 + 短輪詢 + data-href/onclick 支援）"""
        try:
            import re
            import time as _t
            self.logger.info(f"透過時間文字尋找場次: {config.SHOW_TIME}")

            preferred_start = (getattr(config, 'PREFERRED_TIME_START', '') or '').strip()
            preferred_end = (getattr(config, 'PREFERRED_TIME_END', '') or '').strip()
            target_time = (config.SHOW_TIME or '').strip()

            # 短輪詢等待場次渲染（最多 ~6 秒）
            deadline = _t.time() + 6.0
            while _t.time() < deadline:
                candidates = []
                # 1) 直接 booking.aspx 連結
                selectors = [
                    "a[href*='booking.aspx']",
                    "button[href*='booking.aspx']",
                    "a[data-href*='booking.aspx']",
                    "button[data-href*='booking.aspx']",
                    "[onclick*='booking.aspx']",
                    "ul.bookList li a",
                    ".timeTable a, .timeTable button",
                    ".session a, .session button",
                ]
                for sel in selectors:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, sel) if '[' in sel or '.' in sel or sel.startswith('#') else []
                        # 對於含有 booking.aspx 的 onclick 需要用 XPath
                        if sel == "[onclick*='booking.aspx']":
                            elements = self.driver.find_elements(By.XPATH, "//*[@onclick and contains(., 'booking.aspx')]")
                        candidates.extend(elements)
                    except Exception:
                        continue

                # 2) 最後手段：任何看起來像時間的 a/button/span（包含冒號）
                if not candidates:
                    try:
                        maybe_time_nodes = self.driver.find_elements(By.XPATH, "//a[contains(.,':')] | //button[contains(.,':')] | //span[contains(.,':')]/ancestor::a[1]")
                        candidates.extend(maybe_time_nodes)
                    except Exception:
                        pass

                # 過濾有效候選（可見/可點）
                filtered = []
                for el in candidates:
                    try:
                        if not el or not el.is_displayed():
                            continue
                        txt = (el.text or '').strip()
                        # 抽取時間
                        m = re.search(r"(\d{1,2}:\d{2})", txt)
                        time_str = m.group(1) if m else ''
                        filtered.append((el, txt, time_str))
                    except Exception:
                        continue

                if filtered:
                    # 依優先順序挑選
                    chosen = None
                    if target_time:
                        for el, txt, tstr in filtered:
                            if target_time == txt or target_time == tstr or target_time in txt:
                                chosen = (el, txt, tstr)
                                break
                    if not chosen and preferred_start and preferred_end:
                        for el, txt, tstr in filtered:
                            if tstr and preferred_start <= tstr <= preferred_end:
                                chosen = (el, txt, tstr)
                                break
                    if not chosen:
                        chosen = filtered[0]

                    el, txt, tstr = chosen
                    try:
                        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                    except Exception:
                        pass

                    # 若有 data-href 或 onclick 帶 URL，優先直接導向
                    href = ''
                    data_href = ''
                    onclick = ''
                    try:
                        href = (el.get_attribute('href') or '').strip()
                        data_href = (el.get_attribute('data-href') or '').strip()
                        onclick = (el.get_attribute('onclick') or '').strip()
                    except Exception:
                        pass

                    url_to_go = ''
                    if data_href and 'booking.aspx' in data_href:
                        url_to_go = data_href
                    elif onclick and 'booking.aspx' in onclick:
                        m2 = re.search(r"(https?://[^'\"]*booking\.aspx[^'\"]*)", onclick)
                        if m2:
                            url_to_go = m2.group(1)
                    elif href and 'booking.aspx' in href:
                        url_to_go = href

                    if url_to_go:
                        self.driver.get(url_to_go)
                        self.logger.info(f"已直接導向場次 URL: {url_to_go}")
                        return True

                    # 否則嘗試點擊
                    try:
                        el.click()
                    except Exception:
                        try:
                            self.driver.execute_script("arguments[0].click();", el)
                        except Exception:
                            pass
                    self.logger.info(f"已點擊場次: text='{txt}' time='{tstr}'")
                    _t.sleep(0.2)
                    return True

                # 若沒有候選，短暫等待後重試（處理動態渲染/避免 stale）
                _t.sleep(0.1)

            self.logger.error("無法找到任何可用場次（已短輪詢等待）")
            return False
        except Exception as e:
            self.logger.error(f"透過文字點擊時間失敗: {str(e)}")
            return False
    
    def select_seats(self):
        """選擇座位 - 移除等待"""
        try:
            # 直接選擇座位
            seat_selectors = [
                "//div[contains(@class,'seat') and not(contains(@class,'occupied'))]",
                "//td[contains(@class,'seat') and not(contains(@class,'occupied'))]",
                "//span[contains(@class,'seat') and not(contains(@class,'occupied'))]"
            ]
            
            seats_selected = 0
            for selector in seat_selectors:
                try:
                    seats = self.driver.find_elements(By.XPATH, selector)
                    for seat in seats[:config.TICKET_QUANTITY]:
                        self.driver.execute_script("arguments[0].click();", seat)
                        seats_selected += 1
                        if seats_selected >= config.TICKET_QUANTITY:
                            break
                    if seats_selected >= config.TICKET_QUANTITY:
                        break
                except:
                    continue
            
            if seats_selected >= config.TICKET_QUANTITY:
                self.logger.info(f"已選擇 {seats_selected} 個座位")
                return True
            else:
                self.logger.error(f"座位選擇不足，只選到 {seats_selected} 個")
                return False
                
        except Exception as e:
            self.logger.error(f"選擇座位失敗: {str(e)}")
            return False
    
    def wait_for_booking_page(self):
        """等待進入訂票頁面 - 移除等待"""
        try:
            current_url = self.driver.current_url
            if "booking.aspx" in current_url:
                self.logger.info("已進入訂票頁面")
                return True
            else:
                self.logger.warning("尚未進入訂票頁面")
                return False
        except Exception as e:
            self.logger.error(f"檢查訂票頁面失敗: {str(e)}")
            return False
    
    def select_online_payment(self):
        """選擇線上即時付款（智能快取版：忙碌偵測 + 短輪詢 + 分段計時，可配置）"""
        try:
            import time as _t
            t0 = _t.time()

            def doc_ready(driver) -> bool:
                try:
                    return driver.execute_script("return document.readyState") == "complete"
                except Exception:
                    return False

            # 0) 極短時間內等 DOM ready（最多 ~1.5 秒，50ms 間隔）
            # 使用可配置的遮罩等待上限與間隔
            max_busy_wait = getattr(config, 'BOOKING_BUSY_MAX_WAIT_SEC', 2.0)
            busy_poll_interval = getattr(config, 'BOOKING_BUSY_POLL_INTERVAL_SEC', 0.1)

            # 以 50ms 間隔等 DOM ready（最多 ~1.5 秒）
            for _ in range(30):
                if doc_ready(self.driver):
                    break
                _t.sleep(0.05)

            # 忙碌/遮罩偵測：連線中、系統繁忙、loading 遮罩等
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

            # 1) 迅速、連續嘗試點擊「線上即時付款」，避免長等待
            payment_locators = [
                (By.XPATH, "//a[@href='#bookNormal']"),
                (By.XPATH, "//*[contains(normalize-space(.),'線上即時付款')]/ancestor::a[1]"),
            ]
            clicked_payment = False
            seen_busy_log = False
            # 依設定在遮罩存在時短輪詢，總上限 max_busy_wait 秒
            deadline = _t.time() + max_busy_wait
            while _t.time() < deadline:
                if is_busy_overlay_present():
                    if not seen_busy_log:
                        self.logger.info("偵測到『連線中/繁忙』遮罩，短暫等待中...")
                        seen_busy_log = True
                    _t.sleep(busy_poll_interval)
                    continue
                try:
                    el = None
                    for by, xp in payment_locators:
                        found = self.driver.find_elements(by, xp)
                        if found:
                            el = found[0]
                            break
                    if el is None:
                        # 後備（直接用 JS 嘗試觸發）
                        ok = self.driver.execute_script(
                            """
                            const a = document.querySelector("a[href='#bookNormal']") || Array.from(document.querySelectorAll('a')).find(x => x.textContent && x.textContent.includes('線上即時付款'));
                            if (a) { a.scrollIntoView({block:'center'}); a.click(); return true; }
                            return false;
                            """
                        )
                        if ok:
                            clicked_payment = True
                            break
                    else:
                        try:
                            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                        except Exception:
                            pass
                        self.driver.execute_script("arguments[0].click();", el)
                        clicked_payment = True
                        break
                except Exception:
                    _t.sleep(busy_poll_interval)
            t_click = _t.time()
            if clicked_payment:
                self.logger.info(f"已點擊『線上即時付款』，耗時 {(t_click - t0)*1000:.0f} ms")
            else:
                self.logger.warning("未能快速點擊到『線上即時付款』，後續仍嘗試進行")

            # 2) 確保 bookNormal 區塊可見（必要時強制打開）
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

            # 3) 勾選同意（快速重試）
            t2_start = _t.time()
            agree_candidates = [
                (By.NAME, "agree"),
                (By.XPATH, "//*[@id='form-validation-field-0']"),
            ]
            agreed = False
            for _ in range(15):  # 最長 ~1.5 秒
                try:
                    chk = None
                    for by, sel in agree_candidates:
                        els = self.driver.find_elements(by, sel)
                        if els:
                            chk = els[0]
                            break
                    if chk is None:
                        _t.sleep(0.1)
                        continue
                    if hasattr(chk, 'is_selected') and not chk.is_selected():
                        chk.click()
                    else:
                        self.driver.execute_script("arguments[0].click();", chk)
                    agreed = True
                    break
                except Exception:
                    _t.sleep(0.1)
            if agreed:
                self.logger.info(f"已勾選同意條款，耗時 {( _t.time() - t2_start)*1000:.0f} ms")
            else:
                self.logger.warning("未能快速勾選同意條款（可能已預設為勾選或 UI 延遲）")

            # 4) 優先直接導向銷售站（若資料齊全）
            try:
                if getattr(config, 'BOOKING_ENABLE_DIRECT_REDIRECT', True):
                    cinemacode = self.driver.execute_script("return (document.querySelector('input[name=cinemacode]')||{}).value || (new URLSearchParams(location.search)).get('cinemacode') || '';")
                    session_id = self.driver.execute_script("return (document.querySelector('input[name=txtSessionId]')||{}).value || (new URLSearchParams(location.search)).get('txtSessionId') || '';")
                    if cinemacode and session_id:
                        url = f"https://sales.vscinemas.com.tw/VieShowTicketT2/?agree=on&cinemacode={cinemacode}&txtSessionId={session_id}"
                        self.driver.get(url)
                        self.logger.info(f"已直接導向銷售站: {url}")
                        return True
            except Exception:
                pass

            # 5) 點擊提交（短輪詢，避免長等待）
            t3_start = _t.time()
            submit_locators = [
                (By.XPATH, "//div[@id='bookNormal']//input[@type='submit']"),
                (By.XPATH, "//input[@type='submit']"),
            ]
            submitted = False
            for _ in range(20):  # 最長 ~2 秒
                if is_busy_overlay_present():
                    _t.sleep(0.1)
                    continue
                try:
                    btn = None
                    for by, xp in submit_locators:
                        els = self.driver.find_elements(by, xp)
                        if els:
                            btn = els[0]
                            break
                    if btn is None:
                        _t.sleep(0.1)
                        continue
                    try:
                        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
                    except Exception:
                        pass
                    self.driver.execute_script("arguments[0].click();", btn)
                    submitted = True
                    break
                except Exception:
                    _t.sleep(0.1)
            if submitted:
                self.logger.info(f"已點擊『前往訂票』，耗時 {( _t.time() - t3_start)*1000:.0f} ms")

            # 6) 等待跳轉（最短可行，避免白等）
            t_nav = _t.time()
            try:
                nav_wait = getattr(config, 'BOOKING_NAV_WAIT_SEC', 3.0)
                WebDriverWait(self.driver, max(1, int(nav_wait))).until(lambda d: 'sales.vscinemas.com.tw' in d.current_url or 'VieShowTicketT2' in d.current_url or len(d.window_handles) > 1)
                if len(self.driver.window_handles) > 1:
                    self.driver.switch_to.window(self.driver.window_handles[-1])
                self.logger.info(f"完成 booking.aspx → 銷售站 跳轉，耗時 {( _t.time() - t_nav)*1000:.0f} ms；本段總耗時 {( _t.time() - t0):.2f} 秒")
                return True
            except Exception:
                self.logger.warning("未偵測到跳轉完成，可能由網站延遲或已在同視窗開啟。")
                return clicked_payment or submitted

        except Exception as e:
            self.logger.error(f"選擇線上即時付款失敗: {str(e)}")
            return False

    def switch_to_sales_window(self):
        """切換到 sales.vscinemas.com.tw/VieShowTicketT2 視窗或分頁（零等待）"""
        try:
            for handle in self.driver.window_handles:
                try:
                    self.driver.switch_to.window(handle)
                    url = self.driver.current_url
                    if 'sales.vscinemas.com.tw' in url or 'VieShowTicketT2' in url:
                        self.logger.info(f"已切換到銷售站視窗: {url}")
                        return True
                except Exception:
                    continue
            self.logger.warning("未發現銷售站視窗，可能同一視窗內開啟")
            return False
        except Exception as e:
            self.logger.error(f"切換銷售站視窗失敗: {str(e)}")
            return False
    
    def select_ticket_type_and_quantity(self):
        """選擇票種和數量 - 移除等待"""
        try:
            def try_in_current_context() -> bool:
                # 展開一般票種（新/舊版本都嘗試）
                try:
                    general_anchor = self.driver.find_element(By.XPATH, "//*[@id='accordion-4']/div[3]/div[1]/h4/a")
                    try:
                        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", general_anchor)
                    except Exception:
                        pass
                    self.driver.execute_script("arguments[0].click();", general_anchor)
                    self.logger.info("已展開『一般票種』(accordion-4)")
                except Exception:
                    pass
                try:
                    collapse_3 = self.driver.find_element(By.ID, "collapse-3")
                    self.driver.execute_script("arguments[0].classList.add('in');", collapse_3)
                except Exception:
                    pass

                # 設置數量（優先：依屬性尋找；後備：ID；最後：相對於票種文字）
                qty_elements = []
                # 1) 依屬性（更穩定）
                try:
                    attr_xpath = "//select[@class='form-control-s' and @data-pricecode='0063' and @data-hocode='HO00000001']"
                    qty_elements.extend(self.driver.find_elements(By.XPATH, attr_xpath))
                except Exception:
                    pass
                # 2) 後備：ID
                try:
                    qty_elements.extend(self.driver.find_elements(By.ID, "HO000000010063"))
                except Exception:
                    pass
                # 3) 最後：相對於票種文字（全票/一般）找同列的 select
                if not qty_elements:
                    try:
                        rel_xpath_candidates = [
                            "//span[contains(@class,'spName') and contains(normalize-space(.),'全票')]/ancestor::tr[1]//select",
                            "//span[contains(@class,'spName') and contains(normalize-space(.),'一般')]/ancestor::tr[1]//select",
                            "//span[contains(@class,'spName') and (contains(normalize-space(.),'全票') or contains(normalize-space(.),'一般'))]/ancestor::*[self::div or self::li or self::tr][1]//select",
                        ]
                        for xp in rel_xpath_candidates:
                            found = self.driver.find_elements(By.XPATH, xp)
                            if found:
                                qty_elements.extend(found)
                                break
                    except Exception:
                        pass

                target = None
                for el in qty_elements:
                    try:
                        disp = self.driver.execute_script("return getComputedStyle(arguments[0]).display;", el)
                        vis = self.driver.execute_script("return getComputedStyle(arguments[0]).visibility;", el)
                        disab = el.get_attribute('disabled')
                        if disp != 'none' and vis != 'hidden' and not disab:
                            target = el
                            break
                    except Exception:
                        continue
                if not target and qty_elements:
                    target = qty_elements[0]

                if not target:
                    return False

                if target.tag_name.lower() == 'select':
                    try:
                        Select(target).select_by_value(str(config.TICKET_QUANTITY))
                    except Exception:
                        for opt in Select(target).options:
                            if (opt.text or '').strip() == str(config.TICKET_QUANTITY):
                                Select(target).select_by_visible_text(opt.text)
                                break
                else:
                    try:
                        self.driver.execute_script(
                            "arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('change'));",
                            target, str(config.TICKET_QUANTITY)
                        )
                    except Exception:
                        try:
                            target.clear()
                            target.send_keys(str(config.TICKET_QUANTITY))
                        except Exception:
                            return False
                self.logger.info(f"已設置數量: {config.TICKET_QUANTITY}")

                # 點擊繼續
                try:
                    continue_btn = self.driver.find_element(By.ID, "btnDoNext")
                    self.driver.execute_script("arguments[0].click();", continue_btn)
                    self.logger.info("已點擊繼續按鈕")
                    return True
                except Exception:
                    return False

            # 先嘗試目前文件
            if try_in_current_context():
                return True

            # 若當前文件找不到，掃描所有 iframe
            iframes = self.driver.find_elements(By.TAG_NAME, 'iframe')
            for iframe in iframes:
                try:
                    self.driver.switch_to.frame(iframe)
                    if try_in_current_context():
                        return True
                except Exception:
                    pass
                finally:
                    self.driver.switch_to.default_content()

            self.logger.error("找不到可用的數量選擇器")
            return False
                
        except Exception as e:
            self.logger.error(f"選擇票種和數量失敗: {str(e)}")
            return False
    
    def start_ticketing(self):
        """開始搶票流程 - 移除所有等待"""
        try:
            self.logger.info("開始搶票流程")
            
            if not self.navigate_to_ticketing_page():
                return False
            
            if not self.safe_select_cinema():
                return False
            
            if not self.wait_for_movie_list():
                return False
            
            if not self.select_movie():
                return False
            
            if not self.select_date_and_time():
                return False
            
            if not self.wait_for_booking_page():
                return False
            
            if not self.select_online_payment():
                return False
            
            # 可能開新分頁，切換到 sales 子站
            self.switch_to_sales_window()

            if not self.select_ticket_type_and_quantity():
                return False
            
            self.logger.info("搶票流程完成")
            return True
            
        except Exception as e:
            self.logger.error(f"搶票流程失敗: {str(e)}")
            return False
    
    def close(self):
        """關閉瀏覽器"""
        if self.driver:
            self.driver.quit()
            self.logger.info("瀏覽器已關閉")
