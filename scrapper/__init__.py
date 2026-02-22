# Data Scrapper Package
# Provides modular web scraping functionality

from scrapper.http_client import HttpClient
from scrapper.html_parser import HtmlParser
from scrapper.data_extractor import DataExtractor
from scrapper.data_exporter import DataExporter
from scrapper.scrapper import Scrapper, ScrapeResult

__all__ = [
    'HttpClient',
    'HtmlParser',
    'DataExtractor',
    'DataExporter',
    'Scrapper',
    'ScrapeResult',
]

__version__ = '1.0.0'
