#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試在 booking.aspx 頁面點擊「線上即時付款」的耗時與穩定性。
用法：
  python test_booking_click_speed.py --url "https://www.vscinemas.com.tw/vsTicketing/ticketing/booking.aspx?..."
或設定環境變數 BOOKING_URL 後直接執行。

注意：請使用當前有效場次的 booking.aspx URL，避免過期 session。
"""

import argparse
import logging
import os
import time
from enhanced_ticket_bot import EnhancedVieshowTicketBot


def setup_logging():
	logging.basicConfig(
		level=logging.INFO,
		format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
		handlers=[
			logging.FileHandler('test_booking_click_speed.log', encoding='utf-8'),
			logging.StreamHandler()
		]
	)


def parse_args():
	p = argparse.ArgumentParser(description='測試 booking.aspx 點擊流程耗時')
	p.add_argument('--url', type=str, default=os.getenv('BOOKING_URL', '').strip(), help='booking.aspx 完整 URL')
	return p.parse_args()


def main():
	args = parse_args()
	setup_logging()
	logger = logging.getLogger(__name__)

	if not args.url:
		logger.error('未提供 booking.aspx URL。請以 --url 傳入或設定環境變數 BOOKING_URL。')
		return 1

	bot = None
	try:
		logger.info('建立 WebDriver...')
		bot = EnhancedVieshowTicketBot()
		bot.setup_driver()

		logger.info(f'打開 booking.aspx: {args.url}')
		t0 = time.time()
		bot.driver.get(args.url)

		logger.info('開始執行 select_online_payment() ...')
		t1 = time.time()
		success = bot.select_online_payment()
		t2 = time.time()

		logger.info(f'載入頁面耗時: {(t1 - t0):.2f} 秒')
		logger.info(f'選擇線上即時付款耗時: {(t2 - t1):.2f} 秒')
		logger.info(f'總耗時: {(t2 - t0):.2f} 秒')

		if success:
			logger.info('結果: 成功')
			print('RESULT=SUCCESS')
			return 0
		else:
			logger.error('結果: 失敗')
			print('RESULT=FAIL')
			return 2

	except Exception as e:
		logger.exception(f'執行過程發生錯誤: {e}')
		print('RESULT=ERROR')
		return 3
	finally:
		if bot:
			logger.info('關閉瀏覽器...')
			bot.close()


if __name__ == '__main__':
	exit(main())
