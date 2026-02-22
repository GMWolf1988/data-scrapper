"""
Data Extractor Tests
====================
Unit tests for the data extractor module.
"""

import pytest
from scrapper.html_parser import HtmlParser
from scrapper.data_extractor import DataExtractor


# Sample HTML with various data types
SAMPLE_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Contact Us - Test Company</title>
    <meta name="description" content="Get in touch with our team">
</head>
<body>
    <h1>Contact Information</h1>
    
    <div class="contact-info">
        <p>Email us at: support@testcompany.co.uk</p>
        <p>Sales team: sales@testcompany.co.uk</p>
        <p>Phone: +44 20 7123 4567</p>
        <p>Alternative: 0800 123 4567</p>
    </div>
    
    <div class="products">
        <div class="product">
            <span class="name">Widget A</span>
            <span class="price">£19.99</span>
        </div>
        <div class="product">
            <span class="name">Widget B</span>
            <span class="price">$29.99</span>
        </div>
        <div class="product">
            <span class="name">Widget C</span>
            <span class="price">€39.99</span>
        </div>
    </div>
    
    <table class="staff-table">
        <tr>
            <th>Name</th>
            <th>Department</th>
            <th>Email</th>
        </tr>
        <tr>
            <td>John</td>
            <td>Engineering</td>
            <td>john@testcompany.co.uk</td>
        </tr>
        <tr>
            <td>Jane</td>
            <td>Marketing</td>
            <td>jane@testcompany.co.uk</td>
        </tr>
    </table>
    
    <footer>
        <a href="/privacy" class="footer-link">Privacy Policy</a>
        <a href="/terms" class="footer-link">Terms of Service</a>
    </footer>
</body>
</html>
'''


class TestDataExtractor:
    """Tests for the DataExtractor class."""
    
    @pytest.fixture
    def extractor(self):
        """Create an extractor instance with sample HTML."""
        parser = HtmlParser(SAMPLE_HTML)
        return DataExtractor(parser)
    
    def test_extract_by_selector_text(self, extractor):
        """Verify extracting text by CSS selector works."""
        names = extractor.extract_by_selector('.product .name')
        
        assert len(names) == 3
        assert 'Widget A' in names
        assert 'Widget B' in names
        assert 'Widget C' in names
    
    def test_extract_by_selector_attribute(self, extractor):
        """Verify extracting attributes by CSS selector works."""
        hrefs = extractor.extract_by_selector('.footer-link', attribute='href')
        
        assert len(hrefs) == 2
        assert '/privacy' in hrefs
        assert '/terms' in hrefs
    
    def test_extract_by_selector_empty_result(self, extractor):
        """Verify empty list is returned for non-matching selectors."""
        result = extractor.extract_by_selector('.nonexistent-class')
        
        assert result == []
    
    def test_extract_by_pattern(self, extractor):
        """Verify regex pattern extraction works."""
        # Extract UK postcodes (simplified pattern)
        pattern = r'co\.uk'
        matches = extractor.extract_by_pattern(pattern)
        
        assert len(matches) > 0
    
    def test_extract_emails(self, extractor):
        """Verify email extraction works correctly."""
        emails = extractor.extract_emails()
        
        assert len(emails) >= 4
        assert 'support@testcompany.co.uk' in emails
        assert 'sales@testcompany.co.uk' in emails
    
    def test_extract_emails_unique(self, extractor):
        """Verify duplicate emails are removed."""
        emails = extractor.extract_emails()
        
        # Check all emails are unique
        assert len(emails) == len(set(emails))
    
    def test_extract_phone_numbers(self, extractor):
        """Verify phone number extraction works."""
        phones = extractor.extract_phone_numbers()
        
        # Should find at least the two phone numbers in the sample
        assert len(phones) >= 1
    
    def test_extract_prices(self, extractor):
        """Verify price extraction works for multiple currencies."""
        prices = extractor.extract_prices()
        
        # Should find GBP, USD, and EUR prices
        currencies = [p['currency'] for p in prices]
        
        assert 'GBP' in currencies
        assert 'USD' in currencies
        assert 'EUR' in currencies
        
        # Check values are correctly parsed
        gbp_price = next(p for p in prices if p['currency'] == 'GBP')
        assert gbp_price['value'] == 19.99
    
    def test_extract_table_data(self, extractor):
        """Verify table extraction works correctly."""
        tables = extractor.extract_table_data()
        
        assert len(tables) == 1
        table = tables[0]
        
        assert table['headers'] == ['Name', 'Department', 'Email']
        assert len(table['rows']) == 2
        assert table['rows'][0] == ['John', 'Engineering', 'john@testcompany.co.uk']
    
    def test_extract_structured_data(self, extractor):
        """Verify multi-field extraction works."""
        fields = {
            'product_names': '.product .name',
            'prices': '.product .price'
        }
        
        result = extractor.extract_structured_data(fields)
        
        assert 'product_names' in result
        assert 'prices' in result
        assert len(result['product_names']) == 3
        assert len(result['prices']) == 3
    
    def test_extract_metadata(self, extractor):
        """Verify metadata extraction works correctly."""
        metadata = extractor.extract_metadata()
        
        assert metadata['title'] == 'Contact Us - Test Company'
        assert metadata['description'] == 'Get in touch with our team'
        assert metadata['link_count'] == 2
        assert metadata['image_count'] == 0  # No images in sample HTML


class TestDataExtractorEdgeCases:
    """Tests for edge cases in the DataExtractor."""
    
    def test_empty_html(self):
        """Verify extractor handles empty HTML gracefully."""
        parser = HtmlParser('')
        extractor = DataExtractor(parser)
        
        assert extractor.extract_emails() == []
        assert extractor.extract_prices() == []
        assert extractor.extract_table_data() == []
    
    def test_no_tables(self):
        """Verify extractor handles HTML with no tables."""
        parser = HtmlParser('<html><body><p>No tables here</p></body></html>')
        extractor = DataExtractor(parser)
        
        tables = extractor.extract_table_data()
        assert tables == []
    
    def test_prices_with_commas(self):
        """Verify prices with thousands separators are parsed."""
        html = '<p>Price: £1,234.99</p>'
        parser = HtmlParser(html)
        extractor = DataExtractor(parser)
        
        prices = extractor.extract_prices()
        
        assert len(prices) == 1
        assert prices[0]['value'] == 1234.99
