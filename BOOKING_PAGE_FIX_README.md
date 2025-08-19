# 解決威秀搶票機器人卡在 booking.aspx 頁面的問題

## 問題描述

威秀搶票機器人在選擇時間後，應該會自動導航到 `booking.aspx` 頁面，但有時會卡住沒有反應。這個問題通常是由以下原因造成的：

1. **頁面載入延遲**：威秀網站有時載入較慢
2. **元素定位失敗**：頁面結構可能發生變化
3. **等待機制不足**：程式等待時間不夠長
4. **彈出視窗被阻擋**：瀏覽器可能阻擋了新視窗
5. **JavaScript 執行失敗**：頁面互動功能失效

## 解決方案

### 1. 改進的等待機制

我們已經改進了以下方法：

- `select_date_and_time()`: 增加更好的頁面導航檢查
- `wait_for_booking_page()`: 增加頁面狀態驗證
- `select_online_payment()`: 改進元素定位和點擊策略

### 2. 關鍵改進點

#### 頁面導航檢查
```python
# 等待頁面導航到 booking.aspx（重要：確保選擇時間後能正確導航）
try:
    WebDriverWait(self.driver, 15).until(
        lambda d: "booking.aspx" in d.current_url
    )
    self.logger.info("選擇時間後已成功導航到 booking.aspx 頁面")
    return True
except TimeoutException:
    self.logger.warning("選擇時間後未能在 15 秒內導航到 booking.aspx")
    # 檢查是否有彈出視窗或新分頁
    if len(self.driver.window_handles) > 1:
        self.driver.switch_to.window(self.driver.window_handles[-1])
        if "booking.aspx" in self.driver.current_url:
            self.logger.info("在新分頁中發現 booking.aspx")
            return True
```

#### 頁面狀態驗證
```python
def wait_for_booking_page(self):
    """等待進入訂票頁面 - 改進版本，增加更好的頁面狀態檢查"""
    try:
        # 等待頁面載入完成
        try:
            WebDriverWait(self.driver, 10).until(
                lambda d: d.execute_script("return document.readyState") == "complete"
            )
        except TimeoutException:
            self.logger.warning("頁面載入超時，繼續檢查")
        
        # 檢查當前 URL
        current_url = self.driver.current_url
        if "booking.aspx" in current_url:
            # 額外檢查頁面關鍵元素是否存在
            key_elements = [
                "//a[@href='#bookNormal']",  # 線上即時付款連結
                "//div[@id='bookNormal']",   # bookNormal 區塊
                "//input[@name='agree']",    # 同意 checkbox
                "//input[@type='submit']"    # 提交按鈕
            ]
            # ... 元素檢查邏輯
```

#### 改進的元素點擊策略
```python
# 點擊前先檢查元素是否可點擊
if chosen.is_enabled() and chosen.is_displayed():
    try:
        chosen.click()
        self.logger.info(f"已點擊時間連結: {chosen.text.strip()}")
    except Exception:
        self.driver.execute_script("arguments[0].click();", chosen)
        self.logger.info(f"已透過 JS 點擊時間連結: {chosen.text.strip()}")
```

### 3. 使用方法

#### 方法一：使用改進後的機器人
```bash
python test_enhanced_bot.py
```

#### 方法二：使用調試腳本
```bash
python debug_booking_page.py
```

### 4. 常見問題排查

#### 問題 1：頁面載入很慢
**解決方案**：增加等待時間，檢查網路連線
```python
# 在 config.py 中調整等待時間
REFRESH_INTERVAL = 2  # 增加刷新間隔
```

#### 問題 2：元素找不到
**解決方案**：使用調試腳本檢查頁面結構
```bash
python debug_booking_page.py
```

#### 問題 3：彈出視窗被阻擋
**解決方案**：檢查瀏覽器設定，允許彈出視窗
```python
# 在 setup_driver 中添加
chrome_options.add_argument('--disable-popup-blocking')
```

#### 問題 4：JavaScript 執行失敗
**解決方案**：確保頁面完全載入
```python
# 等待頁面完全載入
WebDriverWait(self.driver, 10).until(
    lambda d: d.execute_script("return document.readyState") == "complete"
)
```

### 5. 日誌分析

程式會產生詳細的日誌，幫助診斷問題：

- `test_enhanced_bot.log`: 主要執行日誌
- `debug_booking_page.log`: 調試腳本日誌

關鍵日誌訊息：
- `"已成功導航到 booking.aspx 頁面"`: 成功進入訂票頁面
- `"頁面關鍵元素檢查通過"`: 頁面結構正常
- `"已點擊『線上即時付款』"`: 成功點擊付款選項
- `"成功跳轉到銷售站"`: 完成訂票流程

### 6. 進階調試

如果問題持續存在，可以使用以下方法：

1. **手動檢查**：在瀏覽器中手動執行流程，觀察問題點
2. **網路分析**：使用瀏覽器開發者工具檢查網路請求
3. **元素檢查**：檢查頁面 HTML 結構是否變化
4. **時間調整**：根據網路狀況調整等待時間

### 7. 聯絡支援

如果以上方法都無法解決問題，請提供：

1. 完整的錯誤日誌
2. 瀏覽器版本資訊
3. 網路環境描述
4. 問題發生的具體步驟

## 總結

通過改進等待機制、增加頁面狀態檢查、優化元素定位策略，我們已經大幅提升了威秀搶票機器人的穩定性。如果仍然遇到問題，請使用調試腳本進行詳細診斷，或檢查網路環境和瀏覽器設定。
