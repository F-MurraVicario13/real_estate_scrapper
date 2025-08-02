#!/usr/bin/env python3
"""
Simple test script to verify Chrome/Chromium setup works
"""

import os
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

def test_chrome_setup():
    print("🧪 Testing Chrome/Chromium setup...")
    
    # Get paths from environment
    chromedriver_path = os.getenv('CHROMEDRIVER_PATH', '/usr/local/bin/chromedriver')
    chrome_bin = os.getenv('CHROME_BIN', '/usr/bin/google-chrome')
    
    print(f"📍 ChromeDriver path: {chromedriver_path}")
    print(f"📍 Chrome binary: {chrome_bin}")
    
    # Check if files exist
    if not os.path.exists(chromedriver_path):
        print(f"❌ ChromeDriver not found at {chromedriver_path}")
        # Try alternative paths
        alt_paths = ['/usr/bin/chromedriver', '/usr/local/bin/chromedriver']
        for path in alt_paths:
            if os.path.exists(path):
                print(f"✅ Found ChromeDriver at {path}")
                chromedriver_path = path
                break
        else:
            print("❌ ChromeDriver not found anywhere")
            return False
    
    if not os.path.exists(chrome_bin):
        print(f"❌ Chrome binary not found at {chrome_bin}")
        # Try alternative paths
        alt_bins = ['/usr/bin/chromium', '/usr/bin/google-chrome', '/usr/bin/chromium-browser']
        for bin_path in alt_bins:
            if os.path.exists(bin_path):
                print(f"✅ Found Chrome/Chromium at {bin_path}")
                chrome_bin = bin_path
                break
        else:
            print("❌ Chrome/Chromium not found anywhere")
            return False
    
    # Setup Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--remote-debugging-port=9222")
    chrome_options.binary_location = chrome_bin
    
    try:
        print("🚀 Starting Chrome/Chromium...")
        service = Service(chromedriver_path)
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        print("🌐 Testing navigation...")
        driver.get("https://www.google.com")
        
        title = driver.title
        print(f"📋 Page title: {title}")
        
        if "Google" in title:
            print("✅ Chrome/Chromium test PASSED!")
            result = True
        else:
            print("⚠️  Chrome/Chromium test questionable - unexpected page title")
            result = False
            
        driver.quit()
        return result
        
    except Exception as e:
        print(f"❌ Chrome/Chromium test FAILED: {e}")
        return False

if __name__ == "__main__":
    success = test_chrome_setup()
    sys.exit(0 if success else 1)