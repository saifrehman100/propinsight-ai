#!/bin/bash

echo "Setting up web scrapers..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium

# Install system dependencies for Playwright (Linux/Mac)
echo "Installing Playwright system dependencies..."
playwright install-deps

echo "Scraper setup complete!"
echo ""
echo "To test scrapers, run:"
echo "  python -m pytest tests/ -v"
