from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
import time
import json
import os
from datetime import datetime
import logging
import random
import re

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class RealEstateScraper:
    def __init__(self, headless=True):
        self.headless = headless
        self.driver = None
        self.results = []
        
    def setup_driver(self):
        """Setup Chrome driver with enhanced anti-detection measures"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument("--headless=new")
        
        # Enhanced anti-detection options
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-plugins")
        chrome_options.add_argument("--disable-images")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--allow-running-insecure-content")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Rotate user agents
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ]
        chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")
        
        # Use chromedriver from environment or default path
        chromedriver_path = os.getenv('CHROMEDRIVER_PATH', '/usr/local/bin/chromedriver')
        chrome_bin = os.getenv('CHROME_BIN', '/usr/bin/google-chrome')
        
        # Set Chrome binary path for Chromium compatibility
        chrome_options.binary_location = chrome_bin
        
        try:
            service = Service(chromedriver_path)
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute stealth scripts
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
                "userAgent": random.choice(user_agents)
            })
            self.driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
            
            logger.info("✅ Chrome/Chromium driver initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Chrome driver: {e}")
            logger.error(f"ChromeDriver path: {chromedriver_path}")
            logger.error(f"Chrome binary: {chrome_bin}")
            raise
    
    def random_delay(self, min_delay=2, max_delay=5):
        """Add random delay to mimic human behavior"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)
    
    def close_popups(self):
        """Close any popups or cookie banners with more selectors"""
        popup_selectors = [
            "//button[contains(text(), 'Accept')]",
            "//button[contains(text(), 'OK')]", 
            "//button[contains(text(), 'Close')]",
            "//button[contains(text(), 'Got it')]",
            "//button[contains(text(), 'Continue')]",
            "//button[@aria-label='Close']",
            "//button[contains(@class, 'close')]",
            "//button[contains(@class, 'dismiss')]",
            "//*[@data-testid='dialog-close']",
            "//*[contains(@class, 'modal-close')]",
            "//div[contains(@class, 'cookie')]//button",
            "//div[contains(@class, 'gdpr')]//button"
        ]
        
        for selector in popup_selectors:
            try:
                element = WebDriverWait(self.driver, 2).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                element.click()
                logger.info("✅ Closed popup")
                self.random_delay(1, 3)
                break
            except:
                continue
    
    def scrape_zillow(self, location="New York, NY", max_pages=3):
        """Enhanced Zillow scraper with updated selectors"""
        logger.info(f"🏠 Starting Zillow scrape for: {location}")
        
        # More robust URL formation
        location_formatted = location.lower().replace(' ', '-').replace(',', '').replace('.', '')
        base_url = f"https://www.zillow.com/{location_formatted}/"
        
        try:
            self.driver.get(base_url)
            self.random_delay(3, 6)
            
            # Close popups
            self.close_popups()
            
            # Wait for page to load
            wait = WebDriverWait(self.driver, 15)
            
            for page in range(max_pages):
                logger.info(f"📄 Processing Zillow page {page + 1}")
                
                # Scroll gradually to load content
                self.scroll_page()
                
                # Updated property selectors for current Zillow structure
                property_selectors = [
                    "//div[@data-testid='property-card']",
                    "//article[contains(@class, 'property-card')]",
                    "//div[contains(@class, 'StyledPropertyCardDataWrapper')]",
                    "//div[contains(@class, 'property-card-data')]",
                    "//li[contains(@data-testid, 'result')]",
                    "//div[contains(@class, 'ListItem-c11n')]",
                    "//article[contains(@class, 'list-card')]"
                ]
                
                properties = None
                for selector in property_selectors:
                    try:
                        properties = self.driver.find_elements(By.XPATH, selector)
                        if properties:
                            logger.info(f"✅ Found {len(properties)} properties with selector: {selector}")
                            break
                    except Exception as e:
                        logger.debug(f"Selector failed: {selector} - {e}")
                        continue
                
                if not properties:
                    # Try alternative approach - look for any div with price
                    try:
                        properties = self.driver.find_elements(By.XPATH, "//div[contains(text(), '$')]/..")
                        if properties:
                            logger.info(f"✅ Found {len(properties)} properties using price-based selector")
                    except:
                        pass
                
                if not properties:
                    logger.warning("❌ No properties found on this page")
                    # Save page source for debugging
                    self.save_debug_html(f"zillow_page_{page+1}")
                    continue
                
                # Extract data from each property
                for i, prop in enumerate(properties):
                    try:
                        property_data = self.extract_zillow_data(prop, i)
                        if property_data:
                            self.results.append(property_data)
                            logger.info(f"   ✅ Extracted: {property_data.get('address', f'Property {i+1}')}")
                    except Exception as e:
                        logger.warning(f"   ⚠️ Error extracting property {i+1}: {e}")
                        continue
                
                # Try to go to next page
                if page < max_pages - 1:
                    if not self.navigate_to_next_page():
                        break
        
        except Exception as e:
            logger.error(f"❌ Error scraping Zillow: {e}")
            self.save_debug_html("zillow_error")
    
    def scroll_page(self):
        """Gradually scroll page to load content"""
        total_height = self.driver.execute_script("return document.body.scrollHeight")
        current_height = 0
        
        while current_height < total_height:
            # Scroll down in chunks
            self.driver.execute_script(f"window.scrollTo(0, {current_height + 500});")
            current_height += 500
            self.random_delay(0.5, 1.5)
            
            # Check if new content loaded
            new_height = self.driver.execute_script("return document.body.scrollHeight")
            if new_height > total_height:
                total_height = new_height
    
    def extract_zillow_data(self, property_element, index):
        """Enhanced data extraction for Zillow with more selectors"""
        data = {
            'timestamp': datetime.now().isoformat(),
            'source': 'zillow',
            'index': index
        }
        
        # Enhanced price extraction
        price_selectors = [
            ".//span[contains(@data-testid, 'price')]",
            ".//span[contains(@class, 'PropertyCardWrapper__price')]",
            ".//div[@data-testid='price']",
            ".//span[contains(@class, 'list-card-price')]",
            ".//div[contains(@class, 'StyledPropertyCardDataArea-anchor')]//span",
            ".//*[contains(text(), '$') and contains(@class, 'Text-')]",
            ".//*[text()[contains(., '$')]]"
        ]
        
        for selector in price_selectors:
            try:
                price_elem = property_element.find_element(By.XPATH, selector)
                price_text = price_elem.text.strip()
                if '$' in price_text:
                    data['price'] = price_text
                    break
            except:
                continue
        
        # Enhanced address extraction
        address_selectors = [
            ".//address[@data-testid='property-card-addr']",
            ".//address",
            ".//div[contains(@class, 'list-card-addr')]",
            ".//a[contains(@class, 'property-card-link')]",
            ".//*[contains(@class, 'address')]",
            ".//div[contains(@data-testid, 'property-card-addr')]"
        ]
        
        for selector in address_selectors:
            try:
                addr_elem = property_element.find_element(By.XPATH, selector)
                address_text = addr_elem.text.strip()
                if address_text and len(address_text) > 5:
                    data['address'] = address_text
                    break
            except:
                continue
        
        # Enhanced property details extraction
        details_selectors = [
            ".//ul[@data-testid='property-card-details']",
            ".//ul[contains(@class, 'list-card-details')]",
            ".//div[contains(@class, 'property-card-details')]",
            ".//div[contains(@class, 'StyledPropertyCardHomeDetails')]"
        ]
        
        for selector in details_selectors:
            try:
                details_elem = property_element.find_element(By.XPATH, selector)
                details_text = details_elem.text.lower()
                
                # Extract beds
                beds_match = re.search(r'(\d+)\s*(?:bd|bed)', details_text)
                if beds_match:
                    data['beds'] = beds_match.group(1)
                
                # Extract baths
                baths_match = re.search(r'(\d+\.?\d*)\s*(?:ba|bath)', details_text)
                if baths_match:
                    data['baths'] = baths_match.group(1)
                
                # Extract sqft
                sqft_match = re.search(r'([\d,]+)\s*sqft', details_text)
                if sqft_match:
                    data['sqft'] = sqft_match.group(1)
                
                break
            except:
                continue
        
        # Property link extraction
        link_selectors = [
            ".//a[contains(@href, '/homedetails/')]",
            ".//a[contains(@href, '/b/')]",
            ".//a[contains(@class, 'property-card-link')]"
        ]
        
        for selector in link_selectors:
            try:
                link_elem = property_element.find_element(By.XPATH, selector)
                href = link_elem.get_attribute('href')
                if href:
                    data['link'] = href if href.startswith('http') else f"https://www.zillow.com{href}"
                    break
            except:
                continue
        
        return data if data.get('price') or data.get('address') else None
    
    def navigate_to_next_page(self):
        """Navigate to next page with multiple strategies"""
        next_selectors = [
            "//a[@aria-label='Next page']",
            "//a[contains(@class, 'next')]",
            "//button[contains(@aria-label, 'next')]",
            "//a[contains(text(), 'Next')]"
        ]
        
        for selector in next_selectors:
            try:
                next_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                next_button.click()
                self.random_delay(3, 6)
                return True
            except:
                continue
        
        logger.info("No next page button found")
        return False
    
    def save_debug_html(self, filename):
        """Save page source for debugging"""
        try:
            with open(f"debug_{filename}.html", "w", encoding="utf-8") as f:
                f.write(self.driver.page_source)
            logger.info(f"Debug HTML saved: debug_{filename}.html")
        except Exception as e:
            logger.warning(f"Could not save debug HTML: {e}")
    
    def scrape_realtor_com(self, location="New York, NY", max_pages=2):
        """Enhanced Realtor.com scraper"""
        logger.info(f"🏠 Starting Realtor.com scrape for: {location}")
        
        # Format location for Realtor.com URL
        formatted_location = location.replace(' ', '_').replace(',', '')
        base_url = f"https://www.realtor.com/realestateandhomes-search/{formatted_location}"
        
        try:
            self.driver.get(base_url)
            self.random_delay(3, 6)
            
            self.close_popups()
            
            for page in range(max_pages):
                logger.info(f"📄 Processing Realtor.com page {page + 1}")
                
                # Scroll and wait
                self.scroll_page()
                
                # Find properties with multiple selectors
                property_selectors = [
                    "//div[contains(@class, 'BasePropertyCard')]",
                    "//li[contains(@class, 'component_property-card')]",
                    "//div[contains(@data-testid, 'property-card')]",
                    "//article[contains(@class, 'property-listing')]"
                ]
                
                properties = None
                for selector in property_selectors:
                    try:
                        properties = self.driver.find_elements(By.XPATH, selector)
                        if properties:
                            logger.info(f"✅ Found {len(properties)} properties on Realtor.com")
                            break
                    except:
                        continue
                
                if not properties:
                    logger.warning("❌ No properties found on Realtor.com page")
                    self.save_debug_html(f"realtor_page_{page+1}")
                    continue
                
                for i, prop in enumerate(properties):
                    try:
                        property_data = self.extract_realtor_data(prop, i)
                        if property_data:
                            self.results.append(property_data)
                            logger.info(f"   ✅ Extracted Realtor.com property {i+1}")
                    except Exception as e:
                        logger.warning(f"   ⚠️ Error extracting Realtor.com property {i+1}: {e}")
                
                # Try next page
                if page < max_pages - 1:
                    if not self.navigate_realtor_next_page():
                        break
                        
        except Exception as e:
            logger.error(f"❌ Error scraping Realtor.com: {e}")
            self.save_debug_html("realtor_error")
    
    def navigate_realtor_next_page(self):
        """Navigate to next page on Realtor.com"""
        next_selectors = [
            "//a[@aria-label='Go to next page']",
            "//a[contains(@class, 'next')]",
            "//button[contains(@aria-label, 'next')]"
        ]
        
        for selector in next_selectors:
            try:
                next_btn = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, selector))
                )
                next_btn.click()
                self.random_delay(3, 6)
                return True
            except:
                continue
        
        return False
    
    def extract_realtor_data(self, property_element, index):
        """Enhanced data extraction for Realtor.com"""
        data = {
            'timestamp': datetime.now().isoformat(),
            'source': 'realtor.com',
            'index': index
        }
        
        # Extract price with multiple selectors
        price_selectors = [
            ".//*[contains(@class, 'price')]",
            ".//*[@data-testid='card-price']",
            ".//*[contains(@class, 'Price')]",
            ".//*[contains(text(), '$')]"
        ]
        
        for selector in price_selectors:
            try:
                price_elem = property_element.find_element(By.XPATH, selector)
                price_text = price_elem.text.strip()
                if '$' in price_text:
                    data['price'] = price_text
                    break
            except:
                continue
        
        # Extract address with multiple selectors
        address_selectors = [
            ".//*[contains(@class, 'address')]",
            ".//*[@data-testid='card-address']",
            ".//*[contains(@class, 'Address')]"
        ]
        
        for selector in address_selectors:
            try:
                address_elem = property_element.find_element(By.XPATH, selector)
                address_text = address_elem.text.strip()
                if address_text and len(address_text) > 5:
                    data['address'] = address_text
                    break
            except:
                continue
        
        # Extract beds/baths with enhanced parsing
        detail_selectors = [
            ".//*[contains(@class, 'meta')]",
            ".//*[contains(@class, 'details')]",
            ".//*[@data-testid='card-meta']"
        ]
        
        for selector in detail_selectors:
            try:
                details_elem = property_element.find_element(By.XPATH, selector)
                details_text = details_elem.text.lower()
                
                # Parse beds
                beds_match = re.search(r'(\d+)\s*(?:bed|bd)', details_text)
                if beds_match:
                    data['beds'] = beds_match.group(1)
                
                # Parse baths
                baths_match = re.search(r'(\d+\.?\d*)\s*(?:bath|ba)', details_text)
                if baths_match:
                    data['baths'] = baths_match.group(1)
                
                # Parse sqft
                sqft_match = re.search(r'([\d,]+)\s*(?:sqft|sq)', details_text)
                if sqft_match:
                    data['sqft'] = sqft_match.group(1)
                
                data['details'] = details_text
                break
            except:
                continue
        
        return data if data.get('price') or data.get('address') else None
    
    def save_results(self, filename=None):
        """Enhanced save results with better formatting"""
        if not self.results:
            logger.warning("No results to save")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create output directory
        output_dir = os.getenv('OUTPUT_DIR', '/app/output')
        os.makedirs(output_dir, exist_ok=True)
        
        if not filename:
            csv_filename = os.path.join(output_dir, f"real_estate_listings_{timestamp}.csv")
            json_filename = os.path.join(output_dir, f"real_estate_listings_{timestamp}.json")
        else:
            csv_filename = f"{filename}.csv"
            json_filename = f"{filename}.json"
        
        # Clean and format data
        cleaned_results = []
        for result in self.results:
            cleaned_result = {}
            for key, value in result.items():
                if isinstance(value, str):
                    cleaned_result[key] = value.strip().replace('\n', ' ')
                else:
                    cleaned_result[key] = value
            cleaned_results.append(cleaned_result)
        
        # Save to CSV
        try:
            df = pd.DataFrame(cleaned_results)
            df.to_csv(csv_filename, index=False, encoding='utf-8')
            logger.info(f"✅ Saved {len(cleaned_results)} listings to {csv_filename}")
            
            # Save to JSON
            with open(json_filename, 'w', encoding='utf-8') as f:
                json.dump(cleaned_results, f, indent=2, ensure_ascii=False)
            logger.info(f"✅ Saved {len(cleaned_results)} listings to {json_filename}")
            
            # Print enhanced summary
            self.print_summary(cleaned_results, csv_filename, json_filename)
            
        except Exception as e:
            logger.error(f"❌ Error saving results: {e}")
    
    def print_summary(self, results, csv_file, json_file):
        """Print enhanced summary statistics"""
        print(f"\n📊 SCRAPING SUMMARY:")
        print(f"Total listings: {len(results)}")
        print(f"CSV file: {csv_file}")
        print(f"JSON file: {json_file}")
        
        # Source breakdown
        sources = {}
        for result in results:
            source = result.get('source', 'unknown')
            sources[source] = sources.get(source, 0) + 1
        
        print(f"\n📈 Source breakdown:")
        for source, count in sources.items():
            print(f"  {source}: {count} listings")
        
        # Price statistics
        prices = []
        for result in results:
            price_str = result.get('price', '')
            if price_str and '$' in price_str:
                # Extract numeric price
                price_clean = re.sub(r'[^\d]', '', price_str)
                if price_clean:
                    try:
                        prices.append(int(price_clean))
                    except:
                        pass
        
        if prices:
            print(f"\n💰 Price statistics:")
            print(f"  Average: ${sum(prices) / len(prices):,.0f}")
            print(f"  Median: ${sorted(prices)[len(prices)//2]:,.0f}")
            print(f"  Min: ${min(prices):,.0f}")
            print(f"  Max: ${max(prices):,.0f}")
        
        # Show sample listings
        if results:
            print(f"\n📋 Sample listings:")
            for i, sample in enumerate(results[:3]):
                print(f"\n  Listing {i+1}:")
                print(f"    Price: {sample.get('price', 'N/A')}")
                print(f"    Address: {sample.get('address', 'N/A')}")
                print(f"    Beds: {sample.get('beds', 'N/A')}")
                print(f"    Baths: {sample.get('baths', 'N/A')}")
                print(f"    Source: {sample.get('source', 'N/A')}")
    
    def run_scraper(self, locations=None, zillow=True, realtor=True, max_zillow_pages=3, max_realtor_pages=2):
        """Enhanced main scraper function with configuration"""
        if not locations:
            locations = ["New York, NY"]
        
        try:
            self.setup_driver()
            logger.info(f"🚀 Starting scraper for {len(locations)} locations")
            
            for i, location in enumerate(locations):
                logger.info(f"🏠 Scraping location {i+1}/{len(locations)}: {location}")
                
                if zillow:
                    logger.info("🔍 Starting Zillow scraping...")
                    self.scrape_zillow(location, max_zillow_pages)
                    self.random_delay(2, 4)
                
                if realtor:
                    logger.info("🔍 Starting Realtor.com scraping...")
                    self.scrape_realtor_com(location, max_realtor_pages)
                    self.random_delay(2, 4)
            
            logger.info("💾 Saving results...")
            self.save_results()
            
        except Exception as e:
            logger.error(f"❌ Scraper error: {e}")
        finally:
            if self.driver:
                self.driver.quit()
                logger.info("🔒 Browser closed")

def main():
    """Enhanced main function with configuration options"""
    print("🚀 Starting Enhanced Real Estate Scraper...")
    
    # Configuration
    locations = [
        "New York, NY",
        "Los Angeles, CA", 
        "Miami, FL",
        "Chicago, IL",
        "Houston, TX"
    ]
    
    # Initialize scraper
    scraper = RealEstateScraper(headless=True)
    
    # Run scraper with configuration
    scraper.run_scraper(
        locations=locations[:3],  # Limit to first 3 for testing
        zillow=True,
        realtor=True,
        max_zillow_pages=2,
        max_realtor_pages=2
    )

if __name__ == "__main__":
    main()