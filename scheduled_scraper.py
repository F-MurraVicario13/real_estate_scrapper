import schedule
import time
import json
import os
from datetime import datetime
from real_estate_scraper import RealEstateScraper
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/app/logs/scheduled_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ScheduledScraper:
    def __init__(self, config_file='config.json'):
        self.config = self.load_config(config_file)
        
    def load_config(self, config_file):
        """Load configuration from JSON file"""
        default_config = {
            "locations": [
                "New York, NY",
                "Los Angeles, CA",
                "Chicago, IL",
                "Houston, TX",
                "Miami, FL"
            ],
            "sites": {
                "zillow": True,
                "realtor": True
            },
            "schedule": {
                "daily_at": "09:00",
                "enabled": True
            },
            "output": {
                "directory": "/app/output",
                "format": ["csv", "json"],
                "include_timestamp": True
            },
            "scraper_settings": {
                "headless": True,
                "max_pages_per_site": 3,
                "delay_between_locations": 5
            }
        }
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    user_config = json.load(f)
                    # Merge with defaults
                    default_config.update(user_config)
                    logger.info(f"✅ Loaded config from {config_file}")
            except Exception as e:
                logger.warning(f"⚠️ Error loading config: {e}. Using defaults.")
        else:
            logger.info("📝 Using default configuration")
            # Save default config
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
        
        return default_config
    
    def run_scheduled_scrape(self):
        """Run the scraping job"""
        logger.info("🚀 Starting scheduled scrape job")
        start_time = datetime.now()
        
        try:
            # Initialize scraper
            scraper = RealEstateScraper(
                headless=self.config['scraper_settings']['headless']
            )
            
            # Run scraper with configuration
            scraper.run_scraper(
                locations=self.config['locations'],
                zillow=self.config['sites']['zillow'],
                realtor=self.config['sites']['realtor']
            )
            
            # Move results to output directory if specified
            output_dir = self.config['output']['directory']
            if output_dir and output_dir != '/app':
                os.makedirs(output_dir, exist_ok=True)
                # Logic to move files would go here
            
            end_time = datetime.now()
            duration = end_time - start_time
            
            logger.info(f"✅ Scheduled scrape completed in {duration}")
            
        except Exception as e:
            logger.error(f"❌ Scheduled scrape failed: {e}")
    
    def start_scheduler(self):
        """Start the scheduling system"""
        if not self.config['schedule']['enabled']:
            logger.info("📅 Scheduling disabled in config")
            return
        
        daily_time = self.config['schedule']['daily_at']
        
        # Schedule daily scraping
        schedule.every().day.at(daily_time).do(self.run_scheduled_scrape)
        
        logger.info(f"📅 Scheduled daily scraping at {daily_time}")
        logger.info("⏰ Scheduler started. Waiting for scheduled times...")
        
        # Run immediately on startup (optional)
        logger.info("🔄 Running initial scrape...")
        self.run_scheduled_scrape()
        
        # Keep the scheduler running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

def main():
    """Main function for scheduled scraper"""
    logger.info("🕐 Starting Scheduled Real Estate Scraper")
    
    scheduler = ScheduledScraper()
    scheduler.start_scheduler()

if __name__ == "__main__":
    main()