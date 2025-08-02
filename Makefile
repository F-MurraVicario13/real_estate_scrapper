# Real Estate Scraper Makefile

.PHONY: help build run stop clean logs shell test setup monitor backup quickstart

# Default target
help:
	@echo "Real Estate Scraper Commands:"
	@echo "  build     - Build the Docker image"
	@echo "  run       - Run the scraper once"
	@echo "  schedule  - Run the scheduled scraper"
	@echo "  up        - Start all services with docker-compose"
	@echo "  down      - Stop all services"
	@echo "  logs      - View scraper logs"
	@echo "  shell     - Open shell in scraper container"
	@echo "  clean     - Clean up containers and images"
	@echo "  test      - Test the scraper setup"
	@echo "  setup     - Create directories and config"
	@echo "  quickstart - Setup and run everything"

# Build the Docker image
build:
	@echo "🔨 Building Real Estate Scraper image..."
	@echo "🖥️  Detecting architecture..."
	@if [ "$(uname -m)" = "arm64" ] || [ "$(uname -m)" = "aarch64" ]; then \
		echo "🍎 Apple Silicon detected - using ARM64 compatible build"; \
		docker build --platform linux/arm64 -f Dockerfile -t real-estate-scraper .; \
	else \
		echo "🖥️  x86_64 detected - using standard build"; \
		docker build -t real-estate-scraper .; \
	fi

# Run scraper once
run: build
	@echo "🚀 Running scraper once..."
	docker run --rm \
		-v $$(pwd)/output:/app/output \
		-v $$(pwd)/logs:/app/logs \
		real-estate-scraper

# Run scheduled scraper
schedule: build
	@echo "📅 Starting scheduled scraper..."
	docker run -d \
		--name real-estate-scheduled \
		-v $$(pwd)/output:/app/output \
		-v $$(pwd)/logs:/app/logs \
		-v $$(pwd)/config.json:/app/config.json:ro \
		real-estate-scraper python scheduled_scraper.py

# Start all services
up:
	@echo "🚀 Starting all services..."
	docker-compose up -d

# Stop all services
down:
	@echo "🛑 Stopping all services..."
	docker-compose down

# View logs
logs:
	@echo "📋 Viewing scraper logs..."
	docker-compose logs -f real-estate-scraper

# Open shell in container
shell:
	@echo "🐚 Opening shell in scraper container..."
	docker run --rm -it \
		-v $$(pwd)/output:/app/output \
		-v $$(pwd)/logs:/app/logs \
		real-estate-scraper /bin/bash

# Clean up
clean:
	@echo "🧹 Cleaning up containers and images..."
	docker-compose down -v 2>/dev/null || true
	docker stop real-estate-scheduled 2>/dev/null || true
	docker rm real-estate-scheduled 2>/dev/null || true
	docker rmi real-estate-scraper 2>/dev/null || true
	docker system prune -f

# Test setup
test: build
	@echo "🧪 Testing scraper setup..."
	docker run --rm real-estate-scraper python -c "\
import selenium; \
from selenium import webdriver; \
from selenium.webdriver.chrome.options import Options; \
print('✅ Selenium imported successfully'); \
print('✅ Chrome options available'); \
print('🔧 Testing Chrome setup...'); \
options = Options(); \
options.add_argument('--headless'); \
options.add_argument('--no-sandbox'); \
options.add_argument('--disable-dev-shm-usage'); \
try: \
    from selenium.webdriver.chrome.service import Service; \
    service = Service('/usr/local/bin/chromedriver'); \
    driver = webdriver.Chrome(service=service, options=options); \
    driver.get('https://www.google.com'); \
    print('✅ Chrome driver working correctly'); \
    driver.quit(); \
    print('✅ All tests passed!'); \
except Exception as e: \
    print(f'❌ Test failed: {e}'); \
"

# Create necessary directories
setup:
	@echo "📁 Creating necessary directories..."
	mkdir -p output logs
	@echo "📝 Creating default config..."
	@if [ ! -f config.json ]; then \
		echo '{"locations": ["New York, NY", "Los Angeles, CA"], "sites": {"zillow": true, "realtor": true}, "schedule": {"daily_at": "09:00", "enabled": true}, "scraper_settings": {"headless": true, "max_pages_per_site": 2}}' > config.json; \
	fi
	@echo "✅ Setup complete!"

# Monitor running scraper
monitor:
	@echo "📊 Monitoring scraper performance..."
	watch -n 5 'docker stats --no-stream 2>/dev/null || echo "No containers running"'

# Backup results
backup:
	@echo "💾 Backing up results..."
	tar -czf backup_$$(date +%Y%m%d_%H%M%S).tar.gz output/ logs/ 2>/dev/null || echo "Nothing to backup yet"

# Check if required files exist
check-files:
	@echo "🔍 Checking required files..."
	@if [ ! -f real_estate_scraper.py ]; then echo "❌ Missing: real_estate_scraper.py"; exit 1; fi
	@if [ ! -f Dockerfile ]; then echo "❌ Missing: Dockerfile"; exit 1; fi
	@if [ ! -f requirements.txt ]; then echo "❌ Missing: requirements.txt"; exit 1; fi
	@echo "✅ All required files present"

# Quick start - setup and run
quickstart: check-files setup build test
	@echo "🎉 Quick start complete!"
	@echo "🚀 Running scraper..."
	@$(MAKE) run
	@echo "📋 Check the output/ directory for results"
	@echo "📊 View logs with: make logs"