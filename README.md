# Data Scrapper

A modular, easy-to-use web scraping application built with Python. Originally developed during my time at university, the project was later expanded to include a graphical user interface (GUI), support for exporting data in multiple formats, and full automated test coverage using pytest.

<img width="400" height="400" alt="Screenshot 2026-02-22 090326" src="https://github.com/user-attachments/assets/0aa79a8b-7fc8-4678-8f0d-ca720f4a850c" />

<img width="400" height="400" alt="Screenshot 2026-02-22 090345" src="https://github.com/user-attachments/assets/5af7f4ec-e72c-4130-85ac-be31107af592" />

<img width="400" height="400" alt="Screenshot 2026-02-22 090400" src="https://github.com/user-attachments/assets/745830ea-8f3a-46b1-b15c-6de6a8bccfc7" />

## Features

- **Modular Architecture**: Clean separation of concerns with bite-sized modules
- **GUI Interface**: User-friendly Tkinter interface for easy scraping
- **Command Line Support**: Full CLI for automation and scripting
- **Multiple Export Formats**: JSON, CSV, and Excel export options
- **Comprehensive Tests**: Full test coverage with pytest

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/data-scrapper.git
cd data-scrapper
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### GUI Mode

Launch the graphical interface:
```bash
python main.py
```

### Command Line Mode

Scrape links from a URL:
```bash
python main.py --cli --url https://example.com --type links
```

Scrape and export to JSON:
```bash
python main.py --cli --url https://example.com --type tables --export --format json
```

Available scrape types:
- `links` - Extract all hyperlinks
- `images` - Extract all image sources
- `tables` - Extract table data
- `text` - Extract plain text content
- `contacts` - Extract emails and phone numbers

## Project Structure

```
data-scrapper/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── pytest.ini             # Pytest configuration
├── scrapper/              # Core scraping modules
│   ├── __init__.py
│   ├── http_client.py     # HTTP request handling
│   ├── html_parser.py     # HTML parsing with BeautifulSoup
│   ├── data_extractor.py  # Data extraction logic
│   ├── data_exporter.py   # Export to various formats
│   └── scrapper.py        # Main orchestration class
├── ui/                    # User interface
│   ├── __init__.py
│   └── main_window.py     # Tkinter GUI
└── tests/                 # Automated tests
    ├── __init__.py
    ├── test_http_client.py
    ├── test_html_parser.py
    ├── test_data_extractor.py
    ├── test_data_exporter.py
    └── test_scrapper.py
```

## Running Tests

Run all tests:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=scrapper --cov=ui
```

Run a specific test file:
```bash
pytest tests/test_http_client.py
```

## Module Overview

### HttpClient
Handles HTTP requests with proper error handling, timeouts, and browser-like headers.

### HtmlParser
Wraps BeautifulSoup to provide a clean interface for HTML parsing and DOM navigation.

### DataExtractor
Extracts structured data using CSS selectors, regex patterns, and specialised methods for emails, prices, etc.

### DataExporter
Exports scraped data to JSON, CSV, or Excel formats with automatic timestamped filenames.

### Scrapper
Orchestrates all modules, providing a high-level API for common scraping tasks.

## Legal Notice

Web scraping should be performed responsibly and in accordance with:
- The website's Terms of Service
- robots.txt directives
- Applicable laws and regulations

Always be respectful of server resources and implement appropriate delays between requests when scraping multiple pages.

## Licence

MIT Licence - Feel free to use and modify as needed.
