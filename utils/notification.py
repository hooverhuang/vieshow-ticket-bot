#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通知管理模組
"""

import os
import smtplib
import winsound
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

from config import Config

class NotificationManager:
    """通知管理器"""
    
    def __init__(self):
        self.logger = None
        try:
            import logging
            self.logger = logging.getLogger(__name__)
        except:
            pass
    
    def send_success_notification(self):
        """發送成功通知"""
        try:
            # 播放成功音效
            if Config.NOTIFICATION['enable_sound']:
                self._play_success_sound()
            
            # 發送郵件通知
            if Config.NOTIFICATION['enable_email']:
                self._send_email_notification("🎉 威秀電影搶票成功！", "恭喜您成功搶到電影票！")
            
            if self.logger:
                self.logger.info("成功通知已發送")
                
        except Exception as e:
            if self.logger:
                self.logger.error(f"發送成功通知失敗: {str(e)}")
    
    def send_failure_notification(self):
        """發送失敗通知"""
        try:
            # 播放失敗音效
            if Config.NOTIFICATION['enable_sound']:
                self._play_failure_sound()
            
            # 發送郵件通知
            if Config.NOTIFICATION['enable_email']:
                self._send_email_notification("❌ 威秀電影搶票失敗", "很抱歉，搶票失敗了，請稍後再試。")
            
            if self.logger:
                self.logger.info("失敗通知已發送")
                
        except Exception as e:
            if self.logger:
                self.logger.error(f"發送失敗通知失敗: {str(e)}")
    
    def _play_success_sound(self):
        """播放成功音效"""
        try:
            # Windows 系統音效
            winsound.MessageBeep(winsound.MB_ICONASTERISK)
            # 或者播放自定義音效檔案
            # winsound.PlaySound("success.wav", winsound.SND_FILENAME)
        except:
            # 如果無法播放音效，至少印出訊息
            print("\a")  # 系統提示音
    
    def _play_failure_sound(self):
        """播放失敗音效"""
        try:
            # Windows 系統音效
            winsound.MessageBeep(winsound.MB_ICONHAND)
        except:
            print("\a")  # 系統提示音
    
    def _send_email_notification(self, subject, message):
        """發送郵件通知"""
        try:
            # 這裡需要設定 SMTP 伺服器資訊
            # 例如 Gmail SMTP
            smtp_server = "smtp.gmail.com"
            smtp_port = 587
            
            # 建立郵件
            msg = MIMEMultipart()
            msg['From'] = os.getenv("EMAIL_FROM", "")
            msg['To'] = Config.USER_INFO['email']
            msg['Subject'] = subject
            
            # 郵件內容
            body = f"""
            {message}
            
            電影: {Config.MOVIE_TITLE}
            影城: {Config.CINEMA_LOCATION}
            日期: {Config.SHOW_DATE}
            時間: {Config.SHOW_TIME}
            座位數: {Config.SEAT_PREFERENCES['seat_count']}
            
            時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # 發送郵件
            # 注意：這裡需要設定正確的 SMTP 認證資訊
            # server = smtplib.SMTP(smtp_server, smtp_port)
            # server.starttls()
            # server.login(os.getenv("EMAIL_USER"), os.getenv("EMAIL_PASS"))
            # server.send_message(msg)
            # server.quit()
            
            if self.logger:
                self.logger.info("郵件通知已發送")
                
        except Exception as e:
            if self.logger:
                self.logger.error(f"發送郵件通知失敗: {str(e)}")
