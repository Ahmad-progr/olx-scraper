# OLX Scraper

Python script to fetch new OLX listings for Pakistan based on location, price, and search query.  
It saves new ads in `new_listings.json` and tracks previously seen listings in `saved_listings.json`.

## Requirements

- Python 3.9+
- `requests`
- `beautifulsoup4`
- `lxml`
- `dateparser`

## Usage

```bash
python olx_scraper.py
