# Real Estate Web Scraper with Docker

A comprehensive real estate scraper that extracts property listings from Zillow and Realtor.com using Selenium and Docker.

## 🚀 Quick Start

```bash
# Clone or create project directory
mkdir real-estate-scraper && cd real-estate-scraper

# Copy all the provided files to this directory

# Quick setup and run
make quickstart
```

## 📋 Prerequisites

- Docker and Docker Compose installed
- At least 2GB of free disk space
- Internet connection

## 🏗️ Project Structure

```
real-estate-scraper/
├── Dockerfile                 # Docker image configuration
├── docker-compose.yml        # Multi-service setup
├── requirements.txt          # Python dependencies
├── Makefile                  # Easy command shortcuts
├── real_estate_scraper.py    # Main scraper code
├── scheduled_scraper.py      # Automated scheduling
├── config.json              # Configuration file
├── output/                  # Scraped data output
├── logs/                    # Application logs
└── README.md               # This file
```

## ⚙️ Configuration

Edit `config.json` to customize scraping:

```json
{
  "locations": [
    "New York, NY",
    "Los Angeles, CA",
    "Chicago, IL",
    "Houston, TX",
    "Miami, FL"
  ],
  "sites": {
    "zillow": true,
    "realtor": true
  },
  "schedule": {
    "daily_at": "09:00",
    "enabled": true
  },
  "output": {
    "directory": "/app/output",
    "format": ["csv", "json"],
    "include_timestamp": true
  },
  "scraper_settings": {
    "headless": true,
    "max_pages_per_site": 3,
    "delay_between_locations": 5
  }
}
```

## 🔧 Available Commands

### Basic Commands
```bash
# Build the Docker image
make build

# Run scraper once
make run

# Run scheduled scraper (continuous)
make schedule

# View logs
make logs

# Stop all services
make down

# Clean up everything
make clean
```

### Advanced Commands
```bash
# Start all services (scraper + database)
make up

# Open shell in container for debugging
make shell

# Test the setup
make test

# Monitor performance
make monitor

# Backup results
make backup
```

## 📊 Output Data

The scraper generates two types of output files:

### CSV Format
```csv
timestamp,source,price,address,beds,baths,sqft,link,status
2024-01-15T10:30:00,zillow,$450000,"123 Main St, New York NY",3,2,1200,https://...,For Sale
```

### JSON Format
```json
{
  "timestamp": "2024-01-15T10:30:00",
  "source": "zillow",
  "price": "$450000",
  "address": "123 Main St, New York NY",
  "beds": "3",
  "baths": "2",
  "sqft": "1200",
  "link": "https://...",
  "status": "For Sale"
}
```

## 🕐 Scheduling

The scraper can run on a schedule:

1. **One-time run**: `make run`
2. **Scheduled runs**: `make schedule` (runs daily at configured time)
3. **Docker Compose**: `make up` (includes database and monitoring)

## 🐛 Troubleshooting

### Common Issues

1. **Chrome driver issues**:
   ```bash
   make test  # Test the setup
   ```

2. **Permission errors**:
   ```bash
   sudo chown -R $USER:$USER output/ logs/
   ```

3. **Memory issues**:
   ```bash
   # Increase Docker memory limit to 4GB+
   docker system prune -f  # Clean up space
   ```

4. **Network timeouts**:
   - Check your internet connection
   - Some sites may block automated requests
   - Try running with fewer locations

### Debugging

1. **View detailed logs**:
   ```bash
   make logs
   tail -f logs/scraper.log
   ```

2. **Run in interactive mode**:
   ```bash
   make shell
   python real_estate_scraper.py
   ```

3. **Check container status**:
   ```bash
   docker ps -a
   docker logs real-estate-scraper
   ```

## 📈 Performance Optimization

1. **Reduce locations**: Scrape fewer cities at once
2. **Limit pages**: Set `max_pages_per_site` to 1-2
3. **Increase delays**: Add more delay between requests
4. **Use headless mode**: Keep `headless: true` in config

## 🔒 Legal Considerations

- Respect robots.txt files
- Add appropriate delays between requests
- Don't overload target websites
- Consider using official APIs when available
- Review terms of service for target sites

## 🆘 Support

If you encounter issues:

1. Check the logs: `make logs`
2. Test the setup: `make test`
3. Try cleaning up: `make clean && make build`
4. Run in debug mode: `make shell`

## 📝 Customization

### Adding New Sites

1. Edit `real_estate_scraper.py`
2. Add new scraping method
3. Update configuration
4. Test with `make test`

### Changing Schedule

Edit `config.json`:
```json
{
  "schedule": {
    "daily_at": "06:00",  // Run at 6 AM
    "enabled": true
  }
}
```

### Database Integration

The Docker Compose setup includes PostgreSQL:

1. `make up` - Starts database
2. Access pgAdmin at http://localhost:8080
3. Modify scraper to save to database

## 🎯 Features

- ✅ Multi-site scraping (Zillow, Realtor.com)
- ✅ Docker containerization
- ✅ Scheduled automation
- ✅ Anti-detection measures
- ✅ Comprehensive logging
- ✅ Multiple output formats
- ✅ Easy configuration
- ✅ Database integration ready
- ✅ Performance monitoring