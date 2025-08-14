#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
威秀電影搶票程式測試腳本
"""

import sys
import time
from datetime import datetime
from colorama import init, Fore, Style

from config import Config
from utils.logger import setup_logger

# 初始化 colorama
init(autoreset=True)

def test_config():
    """測試配置檔案"""
    print(f"{Fore.CYAN}=== 配置測試 ==={Style.RESET_ALL}")
    
    print(f"威秀網站: {Config.VIESHOW_BASE_URL}")
    print(f"訂票頁面: {Config.VIESHOW_TICKET_URL}")
    print(f"瀏覽器類型: {Config.BROWSER_TYPE}")
    print(f"無頭模式: {Config.HEADLESS}")
    print(f"刷新間隔: {Config.REFRESH_INTERVAL} 秒")
    print(f"最大重試次數: {Config.MAX_RETRY_COUNT}")
    
    print(f"\n{Fore.GREEN}電影資訊:{Style.RESET_ALL}")
    print(f"  電影名稱: {Config.MOVIE_TITLE}")
    print(f"  影城位置: {Config.CINEMA_LOCATION}")
    print(f"  放映日期: {Config.SHOW_DATE}")
    print(f"  放映時間: {Config.SHOW_TIME}")
    
    print(f"\n{Fore.GREEN}座位偏好:{Style.RESET_ALL}")
    print(f"  偏好排數: {Config.SEAT_PREFERENCES['row']}")
    print(f"  偏好區域: {Config.SEAT_PREFERENCES['section']}")
    print(f"  座位數量: {Config.SEAT_PREFERENCES['seat_count']}")
    
    print(f"\n{Fore.GREEN}個人資訊:{Style.RESET_ALL}")
    print(f"  姓名: {Config.USER_INFO['name']}")
    print(f"  電話: {Config.USER_INFO['phone']}")
    print(f"  信箱: {Config.USER_INFO['email']}")
    
    print(f"\n{Fore.GREEN}通知設定:{Style.RESET_ALL}")
    print(f"  郵件通知: {Config.NOTIFICATION['enable_email']}")
    print(f"  音效通知: {Config.NOTIFICATION['enable_sound']}")
    
    return True

def test_logger():
    """測試日誌功能"""
    print(f"\n{Fore.CYAN}=== 日誌測試 ==={Style.RESET_ALL}")
    
    try:
        logger = setup_logger()
        logger.info("這是一條測試日誌")
        logger.warning("這是一條警告日誌")
        logger.error("這是一條錯誤日誌")
        print(f"{Fore.GREEN}✓ 日誌功能正常{Style.RESET_ALL}")
        return True
    except Exception as e:
        print(f"{Fore.RED}✗ 日誌功能異常: {str(e)}{Style.RESET_ALL}")
        return False

def test_notification():
    """測試通知功能"""
    print(f"\n{Fore.CYAN}=== 通知測試 ==={Style.RESET_ALL}")
    
    try:
        from utils.notification import NotificationManager
        notification = NotificationManager()
        
        print("測試音效通知...")
        if Config.NOTIFICATION['enable_sound']:
            notification._play_success_sound()
            time.sleep(1)
            notification._play_failure_sound()
            print(f"{Fore.GREEN}✓ 音效通知正常{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}⚠ 音效通知已停用{Style.RESET_ALL}")
        
        return True
    except Exception as e:
        print(f"{Fore.RED}✗ 通知功能異常: {str(e)}{Style.RESET_ALL}")
        return False

def test_selenium():
    """測試 Selenium 功能"""
    print(f"\n{Fore.CYAN}=== Selenium 測試 ==={Style.RESET_ALL}")
    
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager
        
        print("正在下載 ChromeDriver...")
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        print("正在測試網頁載入...")
        driver.get("https://www.google.com")
        title = driver.title
        driver.quit()
        
        print(f"{Fore.GREEN}✓ Selenium 功能正常 (載入 Google 成功){Style.RESET_ALL}")
        return True
        
    except Exception as e:
        print(f"{Fore.RED}✗ Selenium 功能異常: {str(e)}{Style.RESET_ALL}")
        return False

def main():
    """主測試函數"""
    print(f"{Fore.YELLOW}威秀電影搶票程式測試{Style.RESET_ALL}")
    print(f"測試時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    tests = [
        ("配置測試", test_config),
        ("日誌測試", test_logger),
        ("通知測試", test_notification),
        ("Selenium 測試", test_selenium)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"{Fore.RED}✗ {test_name} 發生異常: {str(e)}{Style.RESET_ALL}")
    
    print(f"\n{Fore.CYAN}=== 測試結果 ==={Style.RESET_ALL}")
    print(f"通過: {passed}/{total}")
    
    if passed == total:
        print(f"{Fore.GREEN}🎉 所有測試通過！程式可以正常使用。{Style.RESET_ALL}")
    else:
        print(f"{Fore.YELLOW}⚠ 部分測試失敗，請檢查相關設定。{Style.RESET_ALL}")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
