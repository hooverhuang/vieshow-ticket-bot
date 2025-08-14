#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基於威秀網站實際結構的搶票程式主程式
"""

import sys
import time
import logging
from datetime import datetime
from colorama import init, Fore, Style

from config import Config
from realistic_ticket_bot import RealisticVieshowTicketBot
from utils.logger import setup_logger
from utils.notification import NotificationManager

# 初始化 colorama
init(autoreset=True)

def print_banner():
    """顯示程式橫幅"""
    banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║            {Fore.YELLOW}基於威秀網站實際結構的搶票程式{Fore.CYAN}                        ║
║            {Fore.YELLOW}Realistic Vieshow Ticket Bot{Fore.CYAN}                         ║
╚══════════════════════════════════════════════════════════════╝
{Style.RESET_ALL}
"""
    print(banner)

def main():
    """主程式入口"""
    print_banner()
    
    # 設定日誌
    logger = setup_logger()
    logger.info("基於威秀網站實際結構的搶票程式啟動")
    
    try:
        # 檢查配置
        if not Config.MOVIE_TITLE:
            print(f"{Fore.RED}錯誤: 請在 .env 檔案中設定 MOVIE_TITLE{Style.RESET_ALL}")
            return
        
        # 顯示配置資訊
        print(f"{Fore.GREEN}電影名稱: {Config.MOVIE_TITLE}")
        print(f"影城位置: {Config.CINEMA_LOCATION}")
        print(f"放映日期: {Config.SHOW_DATE}")
        print(f"放映時間: {Config.SHOW_TIME}")
        print(f"座位數量: {Config.SEAT_PREFERENCES['seat_count']}{Style.RESET_ALL}")
        print("-" * 50)
        
        # 初始化通知管理器
        notification = NotificationManager()
        
        # 建立基於實際結構的搶票機器人
        bot = RealisticVieshowTicketBot()
        
        # 開始搶票
        print(f"{Fore.YELLOW}開始基於實際結構的搶票流程...{Style.RESET_ALL}")
        success = bot.start_ticketing()
        
        if success:
            print(f"{Fore.GREEN}🎉 搶票流程完成！{Style.RESET_ALL}")
            print(f"{Fore.CYAN}請檢查以下檔案以了解結果：{Style.RESET_ALL}")
            print(f"  - vieshow_final_page.png (最終頁面截圖)")
            print(f"  - vieshow_final_page.html (最終頁面原始碼)")
            notification.send_success_notification()
        else:
            print(f"{Fore.RED}❌ 搶票流程失敗{Style.RESET_ALL}")
            notification.send_failure_notification()
            
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}程式被使用者中斷{Style.RESET_ALL}")
        logger.info("程式被使用者中斷")
    except Exception as e:
        print(f"{Fore.RED}程式發生錯誤: {str(e)}{Style.RESET_ALL}")
        logger.error(f"程式錯誤: {str(e)}")
    finally:
        logger.info("程式結束")

if __name__ == "__main__":
    main()
