#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
簡單的威秀網站測試程式
"""

import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from colorama import init, Fore, Style

init(autoreset=True)

def simple_test():
    """簡單測試威秀網站"""
    driver = None
    try:
        print(f"{Fore.CYAN}開始簡單測試威秀網站...{Style.RESET_ALL}")
        
        # 設定瀏覽器
        chrome_options = Options()
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--ignore-certificate-errors')
        chrome_options.add_argument('--ignore-ssl-errors')
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # 訪問威秀主頁
        print("正在訪問威秀主頁...")
        driver.get("https://www.vscinemas.com.tw")
        time.sleep(5)
        
        print(f"頁面標題: {driver.title}")
        print(f"當前URL: {driver.current_url}")
        
        # 儲存主頁截圖
        driver.save_screenshot("vieshow_homepage.png")
        print("主頁截圖已儲存到 vieshow_homepage.png")
        
        # 儲存主頁原始碼
        with open("vieshow_homepage.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("主頁原始碼已儲存到 vieshow_homepage.html")
        
        # 尋找所有連結
        links = driver.find_elements(By.TAG_NAME, "a")
        print(f"\n找到 {len(links)} 個連結")
        
        # 顯示前10個連結
        for i, link in enumerate(links[:10]):
            try:
                href = link.get_attribute("href")
                text = link.text.strip()
                print(f"  {i+1}. {text[:30]}... -> {href}")
            except:
                pass
        
        # 嘗試直接訪問訂票頁面
        print(f"\n{Fore.YELLOW}嘗試直接訪問訂票頁面...{Style.RESET_ALL}")
        driver.get("https://www.vscinemas.com.tw/vsTicketing/ticketing/ticket.aspx")
        time.sleep(5)
        
        print(f"訂票頁面標題: {driver.title}")
        print(f"訂票頁面URL: {driver.current_url}")
        
        # 儲存訂票頁面截圖
        driver.save_screenshot("vieshow_ticketing.png")
        print("訂票頁面截圖已儲存到 vieshow_ticketing.png")
        
        # 儲存訂票頁面原始碼
        with open("vieshow_ticketing.html", "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print("訂票頁面原始碼已儲存到 vieshow_ticketing.html")
        
        # 分析頁面結構
        print(f"\n{Fore.YELLOW}分析頁面結構...{Style.RESET_ALL}")
        
        # 尋找表單元素
        forms = driver.find_elements(By.TAG_NAME, "form")
        print(f"找到 {len(forms)} 個表單")
        
        # 尋找下拉選單
        selects = driver.find_elements(By.TAG_NAME, "select")
        print(f"找到 {len(selects)} 個下拉選單")
        
        for i, select in enumerate(selects):
            try:
                name = select.get_attribute("name") or select.get_attribute("id") or f"select_{i}"
                options = select.find_elements(By.TAG_NAME, "option")
                print(f"  {i+1}. {name} - {len(options)} 個選項")
                for j, option in enumerate(options[:3]):  # 只顯示前3個選項
                    print(f"    {j+1}. {option.text[:30]}...")
            except:
                pass
        
        # 尋找輸入框
        inputs = driver.find_elements(By.TAG_NAME, "input")
        print(f"找到 {len(inputs)} 個輸入框")
        
        for i, input_elem in enumerate(inputs[:10]):  # 只顯示前10個
            try:
                input_type = input_elem.get_attribute("type")
                input_name = input_elem.get_attribute("name") or input_elem.get_attribute("id") or f"input_{i}"
                print(f"  {i+1}. {input_name} (type: {input_type})")
            except:
                pass
        
        print(f"\n{Fore.GREEN}測試完成！{Style.RESET_ALL}")
        
    except Exception as e:
        print(f"{Fore.RED}測試過程中發生錯誤: {str(e)}{Style.RESET_ALL}")
    
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass

if __name__ == "__main__":
    simple_test()
