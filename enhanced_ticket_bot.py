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
        """選擇日期和時間 - 移除等待；若設定偏好時間段，優先選取該範圍場次"""
        try:
            # 先嘗試在 ticket.aspx 的 movieDay 結構直接選日期與時間
            try:
                day_sections = self.driver.find_elements(By.CSS_SELECTOR, "div.movieDay")
                if day_sections:
                    import re
                    def norm_date(s: str) -> str:
                        nums = re.findall(r"\d+", s or "")
                        if len(nums) >= 3:
                            return f"{nums[0]}{int(nums[1]):02d}{int(nums[2]):02d}"
                        return ""
                    target_norm = norm_date(config.SHOW_DATE or "")

                    for day in day_sections:
                        try:
                            h4_text = day.find_element(By.TAG_NAME, "h4").text
                        except Exception:
                            continue
                        if norm_date(h4_text) != target_norm:
                            continue

                        # 在該日期區塊挑時間
                        links = day.find_elements(By.CSS_SELECTOR, "ul.bookList li a[href*='booking.aspx']")
                        def extract_time(txt: str) -> str:
                            m = re.search(r"(\d{1,2}:\d{2})", txt or "")
                            return m.group(1) if m else None

                        start_pref = (getattr(config, 'PREFERRED_TIME_START', '') or '').strip()
                        end_pref = (getattr(config, 'PREFERRED_TIME_END', '') or '').strip()
                        chosen = None
                        if start_pref and end_pref:
                            for a in links:
                                t = extract_time(a.text.strip())
                                if t and start_pref <= t <= end_pref:
                                    chosen = a
                                    break
                        if not chosen and (config.SHOW_TIME or '').strip():
                            for a in links:
                                if a.text.strip() == (config.SHOW_TIME or '').strip():
                                    chosen = a
                                    break
                        if not chosen and links:
                            chosen = links[0]
                        if chosen:
                            try:
                                self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", chosen)
                            except Exception:
                                pass
                            self.driver.execute_script("arguments[0].click();", chosen)
                            self.logger.info(f"已透過 movieDay 選擇日期與時間: {h4_text} {chosen.text.strip()}")
                            return True
            except Exception:
                pass

            # 記錄時間下拉內容，用於偵測日期變更後是否已刷新
            prev_time_inner_html = None
            try:
                _time_sel = self.driver.find_element(By.ID, "form-validation-field-3")
                prev_time_inner_html = _time_sel.get_attribute("innerHTML")
            except Exception:
                pass
            # 日期下拉：優先 #form-validation-field-1 以 value 等值；後備 #form-validation-field-2 以文字等值
            date_selected = False
            try:
                date_select_el = self.driver.find_element(By.ID, "form-validation-field-1")
                if date_select_el.tag_name.lower() == 'select':
                    sel = Select(date_select_el)
                    import re
                    nums = re.findall(r"\d+", (config.SHOW_DATE or ""))
                    y = nums[0] if len(nums) >= 3 else None
                    mm = nums[1] if len(nums) >= 3 else None
                    dd = nums[2] if len(nums) >= 3 else None
                    if y and mm and dd:
                        target_value = f"{y}/{str(int(mm)).zfill(2)}/{str(int(dd)).zfill(2)}"
                        # 條件等待：目標 value 出現在選單中（避免還未載入完成）
                        try:
                            def _has_target_value(drv):
                                try:
                                    el = drv.find_element(By.ID, "form-validation-field-1")
                                    if el.tag_name.lower() != 'select':
                                        return False
                                    opts = el.find_elements(By.TAG_NAME, 'option')
                                    return any((o.get_attribute('value') or '').strip() == target_value for o in opts)
                                except Exception:
                                    return False
                            WebDriverWait(self.driver, 2).until(_has_target_value)
                        except Exception:
                            pass
                        # 優先用 jQuery 設值後觸發 change；失敗再用 select_by_value
                        try:
                            self.driver.execute_script(
                                "if(window.jQuery){jQuery(arguments[0]).val(arguments[1]).change();} else {arguments[0].value=arguments[1]; arguments[0].dispatchEvent(new Event('change'));}",
                                date_select_el,
                                target_value,
                            )
                            date_selected = True
                            self.logger.info(f"已選擇日期(下拉 value via JS): {target_value}")
                        except Exception:
                            try:
                                sel.select_by_value(target_value)
                                try:
                                    self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", date_select_el)
                                except Exception:
                                    pass
                                date_selected = True
                                self.logger.info(f"已選擇日期(下拉 value/select): {target_value}")
                            except Exception:
                                pass
            except Exception:
                pass
            if not date_selected:
                try:
                    date_select_el = self.driver.find_element(By.ID, "form-validation-field-2")
                    if date_select_el.tag_name.lower() == 'select':
                        sel = Select(date_select_el)
                        def normalize_date_text(s: str):
                            import re
                            s = (s or '').strip()
                            s = re.sub(r"\([^)]*\)", "", s)
                            s = s.replace(" ", "")
                            m = re.findall(r"\d+", s)
                            y = m[0] if len(m) >= 3 else None
                            mm = m[1] if len(m) >= 3 else (m[0] if len(m) == 2 else None)
                            dd = m[2] if len(m) >= 3 else (m[1] if len(m) == 2 else None)
                            if y and mm and dd:
                                mm = mm.zfill(2)
                                dd = dd.zfill(2)
                                return f"{y}{mm}{dd}"
                            return None
                        target_norm = normalize_date_text(config.SHOW_DATE or "")
                        picked = False
                        if target_norm:
                            for opt in sel.options:
                                txt = (opt.text or '').strip()
                                if normalize_date_text(txt) == target_norm:
                                    sel.select_by_visible_text(opt.text)
                                    picked = True
                                    self.logger.info(f"已選擇日期(下拉等值): {txt}")
                                    break
                        if picked:
                            try:
                                self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", date_select_el)
                            except Exception:
                                pass
                            date_selected = True
                except Exception:
                    pass

            # 選擇日期（產生多種日期表示，移除(三)等星期，嘗試多種格式）
            raw = (config.SHOW_DATE or "").strip()
            base = raw.split(" ")[0]
            base = base.split("(")[0].strip().rstrip(")")

            # 拆解數字
            yyyy, mm, dd = None, None, None
            digits = ''.join(ch for ch in base if ch.isdigit())
            if len(digits) >= 8:
                yyyy, mm, dd = digits[0:4], digits[4:6], digits[6:8]
            else:
                # 嘗試以常見分隔符拆分
                for sep in ["/", "-", "."]:
                    if sep in base:
                        parts = base.split(sep)
                        if len(parts) == 3:
                            yyyy, mm, dd = parts[0], parts[1], parts[2]
                        elif len(parts) == 2:
                            mm, dd = parts[0], parts[1]
                        break

            variants = set()
            if yyyy and mm and dd:
                mm2 = str(int(mm))
                dd2 = str(int(dd))
                variants.update({
                    f"{yyyy}/{mm}/{dd}", f"{yyyy}-{mm}-{dd}", f"{yyyy}.{mm}.{dd}",
                    f"{yyyy}/{mm2}/{dd2}", f"{yyyy}-{mm2}-{dd2}",
                    f"{mm}/{dd}", f"{mm2}/{dd2}", f"{mm}-{dd}", f"{mm2}-{dd2}",
                    f"{yyyy}年{mm}月{dd}日", f"{yyyy}年{mm2}月{dd2}日",
                })
                # data-date 常見格式: yyyymmdd
                variants.add(f"{yyyy}{mm}{dd}")
            elif mm and dd:
                mm2 = str(int(mm))
                dd2 = str(int(dd))
                variants.update({f"{mm}/{dd}", f"{mm2}/{dd2}", f"{mm}-{dd}", f"{mm2}-{dd2}", f"{mm}月{dd}日", f"{mm2}月{dd2}日"})

            # 加入原始字串與去除星期的 base
            if raw:
                variants.add(raw)
            if base and base != raw:
                variants.add(base)

            # 若精準下拉未選到，視為失敗（避免誤選其他日期）
            if not date_selected:
                self.logger.error(f"未能在下拉中精準選到日期: {config.SHOW_DATE}")
                return False
            
            # 等待時間下拉完成刷新（條件等待，而非固定 sleep）
            try:
                def _time_dropdown_refreshed(drv):
                    try:
                        el = drv.find_element(By.ID, "form-validation-field-3")
                        inner = el.get_attribute("innerHTML")
                        return inner != prev_time_inner_html
                    except Exception:
                        return False
                WebDriverWait(self.driver, 3).until(_time_dropdown_refreshed)
                self.logger.info("時間下拉已刷新")
            except Exception:
                pass
            
            # 選擇時間
            time_selected = False
            # 先試時間下拉（#form-validation-field-3）
            try:
                time_select_el = self.driver.find_element(By.ID, "form-validation-field-3")
                if time_select_el.tag_name.lower() == 'select':
                    sel_t = Select(time_select_el)
                    start_pref = (getattr(config, 'PREFERRED_TIME_START', '') or '').strip()
                    end_pref = (getattr(config, 'PREFERRED_TIME_END', '') or '').strip()
                    def extract_hhmm(text):
                        import re
                        m = re.search(r"(\d{1,2}:\d{2})", text or '')
                        return m.group(1) if m else None
                    if start_pref and end_pref:
                        for opt in sel_t.options:
                            hhmm = extract_hhmm(opt.text)
                            if hhmm and start_pref <= hhmm <= end_pref:
                                sel_t.select_by_visible_text(opt.text)
                                try:
                                    self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", time_select_el)
                                except Exception:
                                    pass
                                self.logger.info(f"已選擇偏好時間段場次: {opt.text}")
                                time_selected = True
                                break
                    if not time_selected and (config.SHOW_TIME or '').strip():
                        for opt in sel_t.options:
                            if (config.SHOW_TIME or '').strip() in (opt.text or ''):
                                sel_t.select_by_visible_text(opt.text)
                                try:
                                    self.driver.execute_script("arguments[0].dispatchEvent(new Event('change'));", time_select_el)
                                except Exception:
                                    pass
                                self.logger.info(f"已選擇指定時間: {opt.text}")
                                time_selected = True
                                break
            except Exception:
                pass
            # 若設定偏好時間段，優先尋找該範圍 (含邊界)
            try:
                start = config.PREFERRED_TIME_START
                end = config.PREFERRED_TIME_END
                if start and end:
                    # 抓出頁面所有可能時間連結，格式抓 HH:MM
                    all_time_links = self.driver.find_elements(By.XPATH, "//a[normalize-space(string())!='']")
                    def in_range(txt: str) -> bool:
                        import re
                        m = re.search(r"(\d{1,2}:\d{2})", txt)
                        if not m:
                            return False
                        t = m.group(1)
                        return start <= t <= end
                    for a in all_time_links:
                        try:
                            text = (a.text or '').strip()
                            if in_range(text):
                                self.driver.execute_script("arguments[0].click();", a)
                                self.logger.info(f"已選擇偏好時間區間的場次: {text}")
                                time_selected = True
                                break
                        except Exception:
                            continue
            except Exception:
                pass

            # 若未選到偏好時間段，再按 SHOW_TIME 指定時間選
            if not time_selected:
                t = (config.SHOW_TIME or '').strip()
                t_compact = t.replace(':', '')
                time_variants = {t}
                if t_compact:
                    time_variants.add(t_compact)
                # 常見在 data-time、data-session 屬性
                time_attr_templates = [
                    "//*[@data-time='{kw}']",
                    "//*[@data-session='{kw}']",
                    "//*[@data-value='{kw}']",
                    "//*[@value='{kw}']",
                ]
                time_text_templates = [
                    "//a[contains(normalize-space(.), '{kw}')]",
                    "//button[contains(normalize-space(.), '{kw}')]",
                    "//option[contains(normalize-space(.), '{kw}')]",
                    "//*[self::span or self::div][contains(normalize-space(.), '{kw}')]/ancestor::a[1]",
                    "//li[.//a[contains(normalize-space(.), '{kw}')]]//a[contains(normalize-space(.), '{kw}')]",
                ]
                for kw in list(time_variants):
                    for tpl in time_attr_templates:
                        xp = tpl.format(kw=kw)
                        els = self.driver.find_elements(By.XPATH, xp)
                        if els:
                            self.driver.execute_script("arguments[0].click();", els[0])
                            time_selected = True
                            self.logger.info(f"已選擇時間(attr): {kw}")
                            break
                    if time_selected:
                        break
                if not time_selected:
                    for kw in list(time_variants):
                        for tpl in time_text_templates:
                            xp = tpl.format(kw=kw)
                            els = self.driver.find_elements(By.XPATH, xp)
                            if els:
                                self.driver.execute_script("arguments[0].click();", els[0])
                                time_selected = True
                                self.logger.info(f"已選擇時間(text): {kw}")
                                break
                        if time_selected:
                            break
            
            if not time_selected:
                self.logger.error(f"找不到時間: {config.SHOW_TIME}，嘗試關鍵字: {list(time_variants)}")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"選擇日期和時間失敗: {str(e)}")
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
        """選擇線上即時付款（顯性等待 + 防隱藏展開）"""
        try:
            # 1) 點擊「線上即時付款」
            payment_locators = [
                (By.XPATH, "/html/body/article/section/div[3]/ul/li[1]/a"),
                (By.XPATH, "//a[@href='#bookNormal']"),
                (By.XPATH, "//*[contains(normalize-space(.),'線上即時付款')][self::a or self::span or self::div]/ancestor::a[1]"),
            ]
            clicked_payment = False
            for by, xp in payment_locators:
                try:
                    el = self.wait.until(EC.element_to_be_clickable((by, xp)))
                    self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                    time.sleep(0.2)
                    self.driver.execute_script("arguments[0].click();", el)
                    clicked_payment = True
                    self.logger.info("已點擊『線上即時付款』")
                    break
                except Exception:
                    continue

            # 2) 確保 bookNormal 區塊可見
            try:
                bn = self.wait.until(EC.presence_of_element_located((By.ID, "bookNormal")))
                # 若被隱藏，強制顯示
                if 'hidden' in (bn.get_attribute('class') or ''):
                    self.driver.execute_script("arguments[0].classList.remove('hidden'); arguments[0].style.display='block';", bn)
                self.wait.until(EC.visibility_of(bn))
            except Exception:
                pass

            # 3) 勾選同意
            agree_candidates = [
                (By.XPATH, "//*[@id='form-validation-field-0']"),
                (By.NAME, "agree"),
            ]
            for by, sel in agree_candidates:
                try:
                    chk = self.wait.until(EC.element_to_be_clickable((by, sel)))
                    if hasattr(chk, 'is_selected') and not chk.is_selected():
                        chk.click()
                    else:
                        self.driver.execute_script("arguments[0].click();", chk)
                    self.logger.info("已勾選同意條款")
                    break
                except Exception:
                    continue

            # 4) 嘗試直接帶參數導向（若欄位就緒）
            try:
                cinemacode = self.driver.execute_script("return (document.querySelector('input[name=cinemacode]')||{}).value || (new URLSearchParams(location.search)).get('cinemacode') || '';")
                session_id = self.driver.execute_script("return (document.querySelector('input[name=txtSessionId]')||{}).value || (new URLSearchParams(location.search)).get('txtSessionId') || '';")
                if cinemacode and session_id:
                    url = f"https://sales.vscinemas.com.tw/VieShowTicketT2/?agree=on&cinemacode={cinemacode}&txtSessionId={session_id}"
                    self.driver.get(url)
                    self.logger.info(f"已導向銷售站: {url}")
                    return True
            except Exception:
                pass

            # 5) 按『前往訂票』
            submit_locators = [
                (By.XPATH, "//*[@id='checkform']/section/input[1]"),
                (By.XPATH, "//div[@id='bookNormal']//input[@type='submit']"),
                (By.XPATH, "//input[@type='submit']"),
            ]
            for by, xp in submit_locators:
                try:
                    btn = self.wait.until(EC.element_to_be_clickable((by, xp)))
                    self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btn)
                    time.sleep(0.2)
                    self.driver.execute_script("arguments[0].click();", btn)
                    self.logger.info("已點擊『前往訂票』")
                    break
                except Exception:
                    continue

            # 6) 等待跳到 sales 子站或新視窗
            try:
                self.wait.until(lambda d: 'sales.vscinemas.com.tw' in d.current_url or 'VieShowTicketT2' in d.current_url or len(d.window_handles) > 1)
                # 若有新分頁，切換
                if len(self.driver.window_handles) > 1:
                    self.driver.switch_to.window(self.driver.window_handles[-1])
                return True
            except Exception:
                return clicked_payment
            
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
