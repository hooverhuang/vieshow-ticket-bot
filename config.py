# 威秀電影院搶票程式配置檔案
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # 威秀官方網站
    VIESHOW_BASE_URL = "https://www.vscinemas.com.tw"
    VIESHOW_TICKET_URL = "https://www.vscinemas.com.tw/vsTicketing/ticketing/ticket00.aspx"
    
    # 瀏覽器設定
    BROWSER_TYPE = "chrome"  # chrome, firefox, edge
    HEADLESS = False  # 是否使用無頭模式
    
    # 搶票設定
    REFRESH_INTERVAL = 1  # 刷新間隔（秒）
    MAX_RETRY_COUNT = 10  # 最大重試次數
    
    # 電影資訊
    MOVIE_TITLE = os.getenv("MOVIE_TITLE", "奧本海默")  # 電影名稱
    CINEMA_LOCATION = os.getenv("CINEMA_LOCATION", "台北信義威秀影城")  # 影城位置
    SHOW_DATE = os.getenv("SHOW_DATE", "2024-01-15")  # 放映日期 (YYYY-MM-DD)
    SHOW_TIME = os.getenv("SHOW_TIME", "19:30")  # 放映時間 (HH:MM)
    
    # 座位偏好
    SEAT_PREFERENCES = {
        "row": os.getenv("PREFERRED_ROW", ""),  # 偏好排數
        "section": os.getenv("PREFERRED_SECTION", ""),  # 偏好區域
        "seat_count": int(os.getenv("SEAT_COUNT", "2"))  # 座位數量
    }
    
    # 個人資訊
    USER_INFO = {
        "name": os.getenv("USER_NAME", ""),
        "phone": os.getenv("USER_PHONE", ""),
        "email": os.getenv("USER_EMAIL", "")
    }
    
    # 通知設定
    NOTIFICATION = {
        "enable_email": os.getenv("ENABLE_EMAIL", "false").lower() == "true",
        "enable_sound": os.getenv("ENABLE_SOUND", "true").lower() == "true"
    } 
    
    # 偏好時間區間（若設定，將優先選擇該區間的場次）
    PREFERRED_TIME_START = os.getenv("PREFERRED_TIME_START", "18:00")
    PREFERRED_TIME_END = os.getenv("PREFERRED_TIME_END", "22:00")

    # booking.aspx 速度/穩定性調校參數
    # 忙碌遮罩最大等待秒數（總上限）
    BOOKING_BUSY_MAX_WAIT_SEC = float(os.getenv("BOOKING_BUSY_MAX_WAIT_SEC", "2.0"))
    # 忙碌遮罩輪詢間隔（秒）
    BOOKING_BUSY_POLL_INTERVAL_SEC = float(os.getenv("BOOKING_BUSY_POLL_INTERVAL_SEC", "0.1"))
    # 是否啟用直接導向銷售站（若取得 cinemacode 與 session_id）
    BOOKING_ENABLE_DIRECT_REDIRECT = os.getenv("BOOKING_ENABLE_DIRECT_REDIRECT", "true").lower() == "true"
    # 從 booking.aspx 跳轉到銷售站的等待秒數上限
    BOOKING_NAV_WAIT_SEC = float(os.getenv("BOOKING_NAV_WAIT_SEC", "3.0"))

# ---- Module-level aliases for compatibility with current code ----
# 讓程式可以用 config.MOVIE_TITLE 這類模組層級屬性直接存取設定
VIESHOW_BASE_URL = Config.VIESHOW_BASE_URL
VIESHOW_TICKET_URL = Config.VIESHOW_TICKET_URL
# 直接指定常用入口頁（較穩定）
VIESHOW_URL = "https://www.vscinemas.com.tw/vsTicketing/ticketing/ticket.aspx"

BROWSER_TYPE = Config.BROWSER_TYPE
HEADLESS = Config.HEADLESS

REFRESH_INTERVAL = Config.REFRESH_INTERVAL
MAX_RETRY_COUNT = Config.MAX_RETRY_COUNT

MOVIE_TITLE = Config.MOVIE_TITLE
CINEMA_LOCATION = Config.CINEMA_LOCATION
SHOW_DATE = Config.SHOW_DATE
SHOW_TIME = Config.SHOW_TIME

SEAT_PREFERENCES = Config.SEAT_PREFERENCES
TICKET_QUANTITY = int(Config.SEAT_PREFERENCES.get("seat_count", 2))

USER_INFO = Config.USER_INFO
NOTIFICATION = Config.NOTIFICATION
PREFERRED_TIME_START = Config.PREFERRED_TIME_START
PREFERRED_TIME_END = Config.PREFERRED_TIME_END

# booking.aspx 速度/穩定性調校參數（模組層級別名）
BOOKING_BUSY_MAX_WAIT_SEC = Config.BOOKING_BUSY_MAX_WAIT_SEC
BOOKING_BUSY_POLL_INTERVAL_SEC = Config.BOOKING_BUSY_POLL_INTERVAL_SEC
BOOKING_ENABLE_DIRECT_REDIRECT = Config.BOOKING_ENABLE_DIRECT_REDIRECT
BOOKING_NAV_WAIT_SEC = Config.BOOKING_NAV_WAIT_SEC