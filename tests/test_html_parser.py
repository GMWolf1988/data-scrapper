"""
HTML Parser Tests
=================
Unit tests for the HTML parser module.
"""

import pytest
from scrapper.html_parser import HtmlParser


# Sample HTML for testing
SAMPLE_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Test Page</title>
    <meta name="description" content="A test page for scraping">
</head>
<body>
    <h1>Welcome to the Test Page</h1>
    <p class="intro">This is an introductory paragraph.</p>
    <div id="main-content">
        <p>First paragraph in content.</p>
        <p>Second paragraph in content.</p>
    </div>
    <ul class="nav-menu">
        <li><a href="/home">Home</a></li>
        <li><a href="/about">About Us</a></li>
        <li><a href="https://external.com">External Link</a></li>
    </ul>
    <div class="gallery">
        <img src="/images/photo1.jpg" alt="Photo One">
        <img src="/images/photo2.jpg" alt="Photo Two">
        <img src="/images/photo3.jpg">
    </div>
    <table>
        <tr>
            <th>Name</th>
            <th>Age</th>
            <th>City</th>
        </tr>
        <tr>
            <td>Alice</td>
            <td>30</td>
            <td>London</td>
        </tr>
        <tr>
            <td>Bob</td>
            <td>25</td>
            <td>Manchester</td>
        </tr>
    </table>
</body>
</html>
'''


class TestHtmlParser:
    """Tests for the HtmlParser class."""
    
    @pytest.fixture
    def parser(self):
        """Create a parser instance with sample HTML."""
        return HtmlParser(SAMPLE_HTML)
    
    def test_find_elements_by_tag(self, parser):
        """Verify finding elements by tag name works."""
        paragraphs = parser.find_elements_by_tag('p')
        
        assert len(paragraphs) == 3
    
    def test_find_elements_by_class(self, parser):
        """Verify finding elements by class name works."""
        intro = parser.find_elements_by_class('intro')
        
        assert len(intro) == 1
        assert 'introductory' in intro[0].get_text()
    
    def test_find_elements_by_id(self, parser):
        """Verify finding an element by ID works."""
        main_content = parser.find_elements_by_id('main-content')
        
        assert main_content is not None
        assert 'First paragraph' in main_content.get_text()
    
    def test_find_elements_by_id_not_found(self, parser):
        """Verify None is returned for non-existent IDs."""
        result = parser.find_elements_by_id('nonexistent-id')
        
        assert result is None
    
    def test_find_elements_by_selector(self, parser):
        """Verify CSS selector queries work."""
        nav_links = parser.find_elements_by_selector('.nav-menu a')
        
        assert len(nav_links) == 3
    
    def test_get_all_links(self, parser):
        """Verify all links are extracted correctly."""
        links = parser.get_all_links()
        
        assert len(links) == 3
        assert links[0]['href'] == '/home'
        assert links[0]['text'] == 'Home'
    
    def test_get_all_images(self, parser):
        """Verify all images are extracted correctly."""
        images = parser.get_all_images()
        
        assert len(images) == 3
        assert images[0]['src'] == '/images/photo1.jpg'
        assert images[0]['alt'] == 'Photo One'
        # Image without alt should have empty string
        assert images[2]['alt'] == ''
    
    def test_get_text_content(self, parser):
        """Verify text extraction strips HTML tags."""
        text = parser.get_text_content()
        
        assert 'Welcome to the Test Page' in text
        assert '<h1>' not in text
        assert '<p>' not in text
    
    def test_get_title(self, parser):
        """Verify page title is extracted correctly."""
        title = parser.get_title()
        
        assert title == 'Test Page'
    
    def test_get_title_no_title_tag(self):
        """Verify None is returned when no title exists."""
        parser = HtmlParser('<html><body>No title</body></html>')
        
        assert parser.get_title() is None
    
    def test_get_meta_description(self, parser):
        """Verify meta description is extracted correctly."""
        description = parser.get_meta_description()
        
        assert description == 'A test page for scraping'
    
    def test_get_meta_description_not_found(self):
        """Verify None is returned when no meta description exists."""
        parser = HtmlParser('<html><body>No meta</body></html>')
        
        assert parser.get_meta_description() is None
    
    def test_get_tables(self, parser):
        """Verify table data is extracted correctly."""
        tables = parser.get_tables()
        
        assert len(tables) == 1
        table = tables[0]
        
        # Check headers
        assert table[0] == ['Name', 'Age', 'City']
        # Check first data row
        assert table[1] == ['Alice', '30', 'London']
        # Check second data row
        assert table[2] == ['Bob', '25', 'Manchester']
    
    def test_empty_html(self):
        """Verify parser handles empty HTML gracefully."""
        parser = HtmlParser('')
        
        assert parser.get_title() is None
        assert parser.get_all_links() == []
        assert parser.get_all_images() == []
    
    def test_malformed_html(self):
        """Verify parser handles malformed HTML gracefully."""
        malformed = '<html><body><p>Unclosed paragraph<div>Nested wrong</p></div>'
        parser = HtmlParser(malformed)
        
        # Should not raise an exception
        text = parser.get_text_content()
        assert 'Unclosed paragraph' in text
