"""
Main Scrapper Module
====================
Orchestrates the scraping process by combining all modules.
Provides a simple interface for common scraping tasks.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

from scrapper.http_client import HttpClient, HttpResponse
from scrapper.html_parser import HtmlParser
from scrapper.data_extractor import DataExtractor
from scrapper.data_exporter import DataExporter


@dataclass
class ScrapeResult:
    """
    Data class to hold the results of a scraping operation.
    
    Attributes:
        url: The URL that was scraped.
        success: Whether the scraping was successful.
        error_message: Any error message if scraping failed.
        data: The extracted data.
        metadata: Page metadata (title, description, etc.).
    """
    url: str
    success: bool
    error_message: Optional[str] = None
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


class Scrapper:
    """
    Main scrapper class that orchestrates all scraping operations.
    
    This class provides a high-level interface for scraping web pages,
    combining the HTTP client, parser, extractor, and exporter.
    """
    
    def __init__(
        self,
        timeout: int = 30,
        output_dir: str = 'output'
    ):
        """
        Initialise the scrapper.
        
        Args:
            timeout: HTTP request timeout in seconds.
            output_dir: Directory for exported files.
        """
        self.http_client = HttpClient(timeout=timeout)
        self.exporter = DataExporter(output_dir=output_dir)
        
        # These are set after fetching a page
        self._parser: Optional[HtmlParser] = None
        self._extractor: Optional[DataExtractor] = None
        self._last_response: Optional[HttpResponse] = None
    
    def fetch_page(self, url: str) -> ScrapeResult:
        """
        Fetch and prepare a page for scraping.
        
        Args:
            url: The URL to fetch.
            
        Returns:
            ScrapeResult indicating success or failure.
        """
        # Fetch the page
        response = self.http_client.fetch(url)
        self._last_response = response
        
        if not response.success:
            return ScrapeResult(
                url=url,
                success=False,
                error_message=response.error_message
            )
        
        # Parse the HTML
        self._parser = HtmlParser(response.content)
        self._extractor = DataExtractor(self._parser)
        
        # Extract basic metadata
        metadata = self._extractor.extract_metadata()
        
        return ScrapeResult(
            url=response.url,
            success=True,
            metadata=metadata
        )
    
    def scrape_links(self, url: Optional[str] = None) -> ScrapeResult:
        """
        Scrape all links from a page.
        
        Args:
            url: Optional URL to scrape. Uses cached page if not provided.
            
        Returns:
            ScrapeResult containing all links found.
        """
        if url:
            result = self.fetch_page(url)
            if not result.success:
                return result
        
        if not self._parser:
            return ScrapeResult(
                url=url or '',
                success=False,
                error_message='No page loaded. Call fetch_page() first.'
            )
        
        links = self._parser.get_all_links()
        
        return ScrapeResult(
            url=self._last_response.url if self._last_response else '',
            success=True,
            data={'links': links},
            metadata=self._extractor.extract_metadata() if self._extractor else {}
        )
    
    def scrape_images(self, url: Optional[str] = None) -> ScrapeResult:
        """
        Scrape all image sources from a page.
        
        Args:
            url: Optional URL to scrape. Uses cached page if not provided.
            
        Returns:
            ScrapeResult containing all images found.
        """
        if url:
            result = self.fetch_page(url)
            if not result.success:
                return result
        
        if not self._parser:
            return ScrapeResult(
                url=url or '',
                success=False,
                error_message='No page loaded. Call fetch_page() first.'
            )
        
        images = self._parser.get_all_images()
        
        return ScrapeResult(
            url=self._last_response.url if self._last_response else '',
            success=True,
            data={'images': images},
            metadata=self._extractor.extract_metadata() if self._extractor else {}
        )
    
    def scrape_tables(self, url: Optional[str] = None) -> ScrapeResult:
        """
        Scrape all tables from a page.
        
        Args:
            url: Optional URL to scrape. Uses cached page if not provided.
            
        Returns:
            ScrapeResult containing all tables found.
        """
        if url:
            result = self.fetch_page(url)
            if not result.success:
                return result
        
        if not self._extractor:
            return ScrapeResult(
                url=url or '',
                success=False,
                error_message='No page loaded. Call fetch_page() first.'
            )
        
        tables = self._extractor.extract_table_data()
        
        return ScrapeResult(
            url=self._last_response.url if self._last_response else '',
            success=True,
            data={'tables': tables},
            metadata=self._extractor.extract_metadata()
        )
    
    def scrape_text(self, url: Optional[str] = None) -> ScrapeResult:
        """
        Scrape all text content from a page.
        
        Args:
            url: Optional URL to scrape. Uses cached page if not provided.
            
        Returns:
            ScrapeResult containing the page text.
        """
        if url:
            result = self.fetch_page(url)
            if not result.success:
                return result
        
        if not self._parser:
            return ScrapeResult(
                url=url or '',
                success=False,
                error_message='No page loaded. Call fetch_page() first.'
            )
        
        text = self._parser.get_text_content()
        
        return ScrapeResult(
            url=self._last_response.url if self._last_response else '',
            success=True,
            data={'text': text},
            metadata=self._extractor.extract_metadata() if self._extractor else {}
        )
    
    def scrape_by_selector(
        self,
        selector: str,
        url: Optional[str] = None,
        attribute: Optional[str] = None
    ) -> ScrapeResult:
        """
        Scrape elements matching a CSS selector.
        
        Args:
            selector: CSS selector to match elements.
            url: Optional URL to scrape. Uses cached page if not provided.
            attribute: Optional attribute to extract instead of text.
            
        Returns:
            ScrapeResult containing matched elements.
        """
        if url:
            result = self.fetch_page(url)
            if not result.success:
                return result
        
        if not self._extractor:
            return ScrapeResult(
                url=url or '',
                success=False,
                error_message='No page loaded. Call fetch_page() first.'
            )
        
        elements = self._extractor.extract_by_selector(selector, attribute)
        
        return ScrapeResult(
            url=self._last_response.url if self._last_response else '',
            success=True,
            data={'elements': elements, 'selector': selector},
            metadata=self._extractor.extract_metadata()
        )
    
    def scrape_contacts(self, url: Optional[str] = None) -> ScrapeResult:
        """
        Scrape contact information (emails and phone numbers).
        
        Args:
            url: Optional URL to scrape. Uses cached page if not provided.
            
        Returns:
            ScrapeResult containing emails and phone numbers.
        """
        if url:
            result = self.fetch_page(url)
            if not result.success:
                return result
        
        if not self._extractor:
            return ScrapeResult(
                url=url or '',
                success=False,
                error_message='No page loaded. Call fetch_page() first.'
            )
        
        emails = self._extractor.extract_emails()
        phones = self._extractor.extract_phone_numbers()
        
        return ScrapeResult(
            url=self._last_response.url if self._last_response else '',
            success=True,
            data={'emails': emails, 'phone_numbers': phones},
            metadata=self._extractor.extract_metadata()
        )
    
    def export_results(
        self,
        result: ScrapeResult,
        format: str = 'json',
        filename: Optional[str] = None
    ) -> str:
        """
        Export scraping results to a file.
        
        Args:
            result: The ScrapeResult to export.
            format: Export format ('json', 'csv', 'excel').
            filename: Optional custom filename.
            
        Returns:
            Path to the exported file.
        """
        export_data = {
            'url': result.url,
            'metadata': result.metadata,
            'data': result.data
        }
        
        if format == 'json':
            return self.exporter.export_to_json(export_data, filename)
        elif format == 'csv':
            # Flatten data for CSV export
            flat_data = self._flatten_for_csv(result)
            return self.exporter.export_to_csv(flat_data, filename)
        elif format == 'excel':
            flat_data = self._flatten_for_csv(result)
            return self.exporter.export_to_excel(flat_data, filename)
        else:
            raise ValueError(f'Unsupported export format: {format}')
    
    def _flatten_for_csv(self, result: ScrapeResult) -> List[Dict[str, Any]]:
        """
        Flatten nested scrape results for CSV/Excel export.
        
        Args:
            result: The ScrapeResult to flatten.
            
        Returns:
            List of flat dictionaries suitable for CSV export.
        """
        flat_data = []
        
        # Handle different data types
        for key, value in result.data.items():
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        flat_data.append({'type': key, **item})
                    else:
                        flat_data.append({'type': key, 'value': item})
            else:
                flat_data.append({'type': key, 'value': value})
        
        # Return at least one row with metadata if no data
        if not flat_data:
            flat_data = [{'type': 'metadata', **result.metadata}]
        
        return flat_data
