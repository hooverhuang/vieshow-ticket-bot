# 威秀電影搶票程式 (Vieshow Ticket Bot)

一個自動化的威秀電影搶票程式，使用 Python 和 Selenium 來實現自動訂票功能。

## 🎯 功能特色

- 🎬 **自動選擇電影**：根據設定的電影名稱自動選擇
- 🏢 **影城選擇**：支援指定特定威秀影城
- 📅 **日期時間選擇**：自動選擇指定的放映日期和時間
- 💺 **智慧座位選擇**：根據偏好自動選擇最佳座位
- 📝 **自動填寫資料**：自動填入個人聯絡資訊
- 🔔 **即時通知**：搶票成功/失敗時發送通知
- 📊 **詳細日誌**：記錄所有操作過程
- 🎨 **美觀介面**：彩色控制台輸出

## 📋 系統需求

- Python 3.8+
- Google Chrome 瀏覽器
- Windows 10/11 (音效通知功能)

## 🚀 安裝步驟

### 1. 克隆專案
```bash
git clone https://github.com/your-username/vieshow-ticket-bot.git
cd vieshow-ticket-bot
```

### 2. 安裝依賴套件
```bash
pip install -r requirements.txt
```

### 3. 設定環境變數
```bash
# 複製範例檔案
copy env_example.txt .env

# 編輯 .env 檔案，填入您的實際資訊
notepad .env
```

### 4. 設定配置
在 `.env` 檔案中填入以下資訊：

```env
# 電影資訊
MOVIE_TITLE=奧本海默
CINEMA_LOCATION=威秀影城信義威秀
SHOW_DATE=2024-01-15
SHOW_TIME=19:30

# 座位偏好
PREFERRED_ROW=H
PREFERRED_SECTION=中間
SEAT_COUNT=2

# 個人資訊
USER_NAME=您的姓名
USER_PHONE=0912345678
USER_EMAIL=your.email@example.com

# 通知設定
ENABLE_EMAIL=false
ENABLE_SOUND=true
```

## 🎮 使用方法

### 基本使用
```bash
python main.py
```

### 無頭模式 (背景執行)
在 `config.py` 中設定：
```python
HEADLESS = True
```

## 📁 專案結構

```
vieshow-ticket-bot/
├── main.py              # 主程式入口
├── ticket_bot.py        # 搶票機器人核心
├── config.py            # 配置檔案
├── requirements.txt     # 依賴套件
├── env_example.txt      # 環境變數範例
├── README.md           # 專案說明
├── utils/              # 工具模組
│   ├── __init__.py
│   ├── logger.py       # 日誌管理
│   └── notification.py # 通知管理
└── logs/               # 日誌檔案目錄
```

## ⚙️ 配置說明

### 電影資訊設定
- `MOVIE_TITLE`: 電影名稱 (部分匹配即可)
- `CINEMA_LOCATION`: 影城位置
- `SHOW_DATE`: 放映日期 (YYYY-MM-DD 格式)
- `SHOW_TIME`: 放映時間 (HH:MM 格式)

### 座位偏好設定
- `PREFERRED_ROW`: 偏好排數 (如 H, I, J)
- `PREFERRED_SECTION`: 偏好區域 (如 中間, 左側, 右側)
- `SEAT_COUNT`: 座位數量

### 通知設定
- `ENABLE_EMAIL`: 是否啟用郵件通知
- `ENABLE_SOUND`: 是否啟用音效通知

## 🔧 進階設定

### 自定義 CSS 選擇器
如果威秀網站結構改變，您可能需要更新 `ticket_bot.py` 中的 CSS 選擇器：

```python
# 電影選擇器
movie_elements = self.wait.until(
    EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".movie-item"))
)

# 影城選擇器
cinema_elements = self.wait.until(
    EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".cinema-item"))
)
```

### 調整等待時間
在 `config.py` 中調整：
```python
REFRESH_INTERVAL = 1  # 刷新間隔（秒）
MAX_RETRY_COUNT = 10  # 最大重試次數
```

## 🚨 注意事項

1. **合法使用**：請確保您的使用符合威秀影城的服務條款
2. **頻率限制**：避免過於頻繁的請求，以免被網站封鎖
3. **個人資料**：請妥善保護您的個人資訊
4. **網路連線**：確保網路連線穩定
5. **瀏覽器版本**：建議使用最新版本的 Chrome 瀏覽器

## 🐛 故障排除

### 常見問題

1. **ChromeDriver 錯誤**
   ```bash
   # 重新安裝 webdriver-manager
   pip install --upgrade webdriver-manager
   ```

2. **找不到元素**
   - 檢查威秀網站是否更新了頁面結構
   - 更新相應的 CSS 選擇器

3. **網路連線問題**
   - 檢查網路連線
   - 嘗試使用 VPN

4. **權限問題**
   - 以管理員身份執行 PowerShell
   - 檢查防火牆設定

## 📝 日誌檔案

程式會在 `logs/` 目錄下產生日誌檔案：
- `vieshow_bot_YYYYMMDD.log`: 每日日誌檔案
- 自動輪轉，最多保留 5 個檔案

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！

## 📄 授權

本專案採用 MIT 授權條款。

## ⚠️ 免責聲明

本程式僅供學習和研究使用。使用者需自行承擔使用風險，並遵守相關網站的使用條款。作者不承擔任何因使用本程式而產生的責任。

---

**祝您搶票成功！** 🎉
