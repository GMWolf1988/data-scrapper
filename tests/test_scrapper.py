"""
Scrapper Integration Tests
==========================
Unit tests for the main Scrapper class.
Tests the integration of all modules.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from scrapper.scrapper import Scrapper, ScrapeResult
from scrapper.http_client import HttpResponse


# Sample HTML for mocking
SAMPLE_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Test Page</title>
    <meta name="description" content="A test description">
</head>
<body>
    <h1>Welcome</h1>
    <p>Contact us at test@example.com or call 01onal 234 5678</p>
    <a href="/about">About</a>
    <a href="/contact">Contact</a>
    <img src="/logo.png" alt="Logo">
    <table>
        <tr><th>Name</th><th>Value</th></tr>
        <tr><td>Item A</td><td>100</td></tr>
    </table>
</body>
</html>
'''


class TestScrapeResult:
    """Tests for the ScrapeResult data class."""
    
    def test_successful_result(self):
        """Verify successful result is created correctly."""
        result = ScrapeResult(
            url='https://example.com',
            success=True,
            data={'links': [{'href': '/page', 'text': 'Page'}]},
            metadata={'title': 'Test'}
        )
        
        assert result.success is True
        assert result.url == 'https://example.com'
        assert len(result.data['links']) == 1
    
    def test_failed_result(self):
        """Verify failed result is created correctly."""
        result = ScrapeResult(
            url='https://example.com',
            success=False,
            error_message='Connection failed'
        )
        
        assert result.success is False
        assert result.error_message == 'Connection failed'
    
    def test_default_values(self):
        """Verify default values are set correctly."""
        result = ScrapeResult(url='https://example.com', success=True)
        
        assert result.data == {}
        assert result.metadata == {}
        assert result.error_message is None


class TestScrapper:
    """Tests for the Scrapper class."""
    
    @pytest.fixture
    def mock_successful_fetch(self):
        """Create a mock for successful HTTP fetch."""
        with patch('scrapper.http_client.HttpClient.fetch') as mock:
            mock.return_value = HttpResponse(
                content=SAMPLE_HTML,
                status_code=200,
                url='https://example.com',
                success=True
            )
            yield mock
    
    @pytest.fixture
    def mock_failed_fetch(self):
        """Create a mock for failed HTTP fetch."""
        with patch('scrapper.http_client.HttpClient.fetch') as mock:
            mock.return_value = HttpResponse(
                content='',
                status_code=0,
                url='https://example.com',
                success=False,
                error_message='Connection refused'
            )
            yield mock
    
    def test_initialization(self, tmp_path):
        """Verify scrapper initialises correctly."""
        scrapper = Scrapper(timeout=60, output_dir=str(tmp_path))
        
        assert scrapper.http_client.timeout == 60
    
    def test_fetch_page_success(self, mock_successful_fetch, tmp_path):
        """Verify successful page fetch."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.fetch_page('https://example.com')
        
        assert result.success is True
        assert result.metadata['title'] == 'Test Page'
    
    def test_fetch_page_failure(self, mock_failed_fetch, tmp_path):
        """Verify failed page fetch returns error."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.fetch_page('https://example.com')
        
        assert result.success is False
        assert 'Connection refused' in result.error_message
    
    def test_scrape_links(self, mock_successful_fetch, tmp_path):
        """Verify link scraping works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_links('https://example.com')
        
        assert result.success is True
        assert 'links' in result.data
        assert len(result.data['links']) == 2
    
    def test_scrape_images(self, mock_successful_fetch, tmp_path):
        """Verify image scraping works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_images('https://example.com')
        
        assert result.success is True
        assert 'images' in result.data
        assert len(result.data['images']) == 1
    
    def test_scrape_tables(self, mock_successful_fetch, tmp_path):
        """Verify table scraping works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_tables('https://example.com')
        
        assert result.success is True
        assert 'tables' in result.data
        assert len(result.data['tables']) == 1
    
    def test_scrape_text(self, mock_successful_fetch, tmp_path):
        """Verify text scraping works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_text('https://example.com')
        
        assert result.success is True
        assert 'text' in result.data
        assert 'Welcome' in result.data['text']
    
    def test_scrape_contacts(self, mock_successful_fetch, tmp_path):
        """Verify contact scraping works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_contacts('https://example.com')
        
        assert result.success is True
        assert 'emails' in result.data
        assert 'test@example.com' in result.data['emails']
    
    def test_scrape_by_selector(self, mock_successful_fetch, tmp_path):
        """Verify custom selector scraping works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_by_selector('a', 'https://example.com')
        
        assert result.success is True
        assert 'elements' in result.data
        assert len(result.data['elements']) == 2
    
    def test_scrape_by_selector_with_attribute(self, mock_successful_fetch, tmp_path):
        """Verify selector with attribute extraction works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_by_selector('a', 'https://example.com', attribute='href')
        
        assert result.success is True
        assert '/about' in result.data['elements']
    
    def test_scrape_without_fetching_first(self, tmp_path):
        """Verify scraping without fetching returns error."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        # Don't call fetch_page or pass URL
        result = scrapper.scrape_links()
        
        assert result.success is False
        assert 'No page loaded' in result.error_message
    
    def test_uses_cached_page(self, mock_successful_fetch, tmp_path):
        """Verify scrapper uses cached page when URL not provided."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        
        # First fetch the page
        scrapper.fetch_page('https://example.com')
        
        # Then scrape without providing URL
        result = scrapper.scrape_links()
        
        assert result.success is True
        # Fetch should only be called once
        assert mock_successful_fetch.call_count == 1
    
    def test_export_results_json(self, mock_successful_fetch, tmp_path):
        """Verify JSON export works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_links('https://example.com')
        
        filepath = scrapper.export_results(result, format='json')
        
        assert filepath.endswith('.json')
    
    def test_export_results_csv(self, mock_successful_fetch, tmp_path):
        """Verify CSV export works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_links('https://example.com')
        
        filepath = scrapper.export_results(result, format='csv')
        
        assert filepath.endswith('.csv')
    
    def test_export_results_invalid_format(self, mock_successful_fetch, tmp_path):
        """Verify invalid export format raises error."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        result = scrapper.scrape_links('https://example.com')
        
        with pytest.raises(ValueError, match='Unsupported'):
            scrapper.export_results(result, format='invalid')


class TestScrapperFlattenData:
    """Tests for the data flattening functionality."""
    
    def test_flatten_list_of_dicts(self, tmp_path):
        """Verify flattening list of dictionaries works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        
        result = ScrapeResult(
            url='https://example.com',
            success=True,
            data={'links': [
                {'href': '/a', 'text': 'A'},
                {'href': '/b', 'text': 'B'},
            ]}
        )
        
        flat = scrapper._flatten_for_csv(result)
        
        assert len(flat) == 2
        assert flat[0]['type'] == 'links'
        assert flat[0]['href'] == '/a'
    
    def test_flatten_list_of_strings(self, tmp_path):
        """Verify flattening list of strings works."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        
        result = ScrapeResult(
            url='https://example.com',
            success=True,
            data={'items': ['one', 'two', 'three']}
        )
        
        flat = scrapper._flatten_for_csv(result)
        
        assert len(flat) == 3
        assert flat[0]['value'] == 'one'
    
    def test_flatten_empty_data(self, tmp_path):
        """Verify flattening empty data returns metadata row."""
        scrapper = Scrapper(output_dir=str(tmp_path))
        
        result = ScrapeResult(
            url='https://example.com',
            success=True,
            data={},
            metadata={'title': 'Test'}
        )
        
        flat = scrapper._flatten_for_csv(result)
        
        assert len(flat) == 1
        assert flat[0]['type'] == 'metadata'
        assert flat[0]['title'] == 'Test'
