# Dockerfile specifically for Apple Silicon (ARM64)
FROM --platform=linux/arm64 python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    curl \
    unzip \
    gnupg \
    software-properties-common \
    apt-transport-https \
    ca-certificates \
    xvfb \
    && rm -rf /var/lib/apt/lists/*

# Install Chromium (ARM64 compatible)
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Verify installations
RUN which chromium && which chromedriver && \
    chromium --version && chromedriver --version

# Set work directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories for output with proper permissions
RUN mkdir -p /app/output /app/logs && \
    chmod 755 /app/output /app/logs

# Set environment variables for the scraper
ENV CHROMEDRIVER_PATH=/usr/bin/chromedriver
ENV CHROME_BIN=/usr/bin/chromium
ENV OUTPUT_DIR=/app/output

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash scraper && \
    chown -R scraper:scraper /app

# Switch to non-root user (uncomment when ready for production)
# USER scraper

# Create volume mount points
VOLUME ["/app/output", "/app/logs"]

# Default command
CMD ["python", "real_estate_scraper.py"]