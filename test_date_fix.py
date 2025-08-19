#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試日期處理修復
"""

import re

def test_date_normalization():
    """測試日期正規化函數"""
    test_dates = [
        "2025/08/20(六)",
        "2025/08/21(日)",
        "2025-08-22(一)",
        "2025.08.23(二)",
        "2025年08月24日(三)",
        "2025/08/25(四)",
        "2025/08/26(五)"
    ]
    
    print("測試日期正規化:")
    for date_str in test_dates:
        # 移除星期資訊
        clean_date = re.sub(r'\([^)]*\)', '', date_str)
        clean_date = clean_date.strip()
        
        # 提取數字
        nums = re.findall(r"\d+", clean_date)
        if len(nums) >= 3:
            normalized = f"{nums[0]}{int(nums[1]):02d}{int(nums[2]):02d}"
        else:
            normalized = "無法解析"
        
        print(f"  原始: {date_str}")
        print(f"  清理: {clean_date}")
        print(f"  正規化: {normalized}")
        print()

def test_date_matching():
    """測試日期匹配邏輯"""
    config_date = "2025/08/20(六)"
    option_dates = [
        "2025/08/20(六)",
        "2025/08/21(日)",
        "2025/08/22(一)",
        "2025-08-20",
        "2025.08.20"
    ]
    
    print("測試日期匹配:")
    print(f"目標日期: {config_date}")
    print()
    
    for option in option_dates:
        # 移除星期資訊進行比較
        clean_option = re.sub(r'\([^)]*\)', '', option).strip()
        clean_config = re.sub(r'\([^)]*\)', '', config_date).strip()
        
        matches = (clean_config in clean_option or 
                  clean_config in option or
                  config_date in option)
        
        print(f"  選項: {option}")
        print(f"  清理後: {clean_option}")
        print(f"  匹配: {'是' if matches else '否'}")
        print()

if __name__ == "__main__":
    test_date_normalization()
    test_date_matching()
