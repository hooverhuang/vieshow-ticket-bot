#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威秀網站結構分析工具
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from colorama import init, Fore, Style

init(autoreset=True)

def analyze_vieshow_website():
    """分析威秀網站結構"""
    driver = None
    try:
        print(f"{Fore.CYAN}正在分析威秀網站結構...{Style.RESET_ALL}")
        
        # 設定瀏覽器
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        wait = WebDriverWait(driver, 10)
        
        # 訪問威秀網站
        print("正在訪問威秀網站...")
        driver.get("https://www.vscinemas.com.tw")
        time.sleep(3)
        
        print(f"{Fore.GREEN}✓ 成功載入威秀首頁{Style.RESET_ALL}")
        print(f"頁面標題: {driver.title}")
        
        # 尋找訂票連結
        print(f"\n{Fore.YELLOW}尋找訂票相關連結...{Style.RESET_ALL}")
        
        # 尋找所有連結
        links = driver.find_elements(By.TAG_NAME, "a")
        ticketing_links = []
        
        for link in links:
            try:
                href = link.get_attribute("href")
                text = link.text.strip()
                if href and ("ticketing" in href.lower() or "訂票" in text or "購票" in text):
                    ticketing_links.append({
                        "text": text,
                        "href": href
                    })
            except:
                continue
        
        print(f"找到 {len(ticketing_links)} 個訂票相關連結:")
        for i, link in enumerate(ticketing_links, 1):
            print(f"  {i}. {link['text']} -> {link['href']}")
        
        # 嘗試訪問訂票頁面
        if ticketing_links:
            print(f"\n{Fore.YELLOW}嘗試訪問訂票頁面...{Style.RESET_ALL}")
            ticketing_url = ticketing_links[0]['href']
            driver.get(ticketing_url)
            time.sleep(5)
            
            print(f"訂票頁面標題: {driver.title}")
            
            # 分析頁面結構
            print(f"\n{Fore.YELLOW}分析頁面元素...{Style.RESET_ALL}")
            
            # 尋找可能的電影選擇元素
            movie_selectors = [
                ".movie-item", ".movie", ".film-item", ".film",
                "[class*='movie']", "[class*='film']",
                "select[name*='movie']", "select[id*='movie']"
            ]
            
            for selector in movie_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        print(f"找到元素 '{selector}': {len(elements)} 個")
                        for i, elem in enumerate(elements[:3]):  # 只顯示前3個
                            try:
                                text = elem.text.strip()
                                if text:
                                    print(f"  {i+1}. {text[:50]}...")
                            except:
                                pass
                except:
                    continue
            
            # 尋找可能的影城選擇元素
            cinema_selectors = [
                ".cinema-item", ".cinema", ".theater-item", ".theater",
                "[class*='cinema']", "[class*='theater']",
                "select[name*='cinema']", "select[id*='cinema']"
            ]
            
            for selector in cinema_selectors:
                try:
                    elements = driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        print(f"找到元素 '{selector}': {len(elements)} 個")
                        for i, elem in enumerate(elements[:3]):
                            try:
                                text = elem.text.strip()
                                if text:
                                    print(f"  {i+1}. {text[:50]}...")
                            except:
                                pass
                except:
                    continue
            
            # 儲存頁面原始碼以供分析
            print(f"\n{Fore.YELLOW}儲存頁面原始碼...{Style.RESET_ALL}")
            with open("vieshow_page_source.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("頁面原始碼已儲存到 vieshow_page_source.html")
            
        else:
            print(f"{Fore.RED}未找到訂票連結{Style.RESET_ALL}")
        
        print(f"\n{Fore.GREEN}網站分析完成！{Style.RESET_ALL}")
        
    except Exception as e:
        print(f"{Fore.RED}分析過程中發生錯誤: {str(e)}{Style.RESET_ALL}")
    
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass

if __name__ == "__main__":
    analyze_vieshow_website()
