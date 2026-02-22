"""
HTML Parser Module
==================
Parses HTML content using BeautifulSoup.
Provides methods to navigate and search the DOM structure.
"""

from bs4 import BeautifulSoup
from typing import Optional, List


class HtmlParser:
    """
    A wrapper around BeautifulSoup for parsing HTML content.
    
    This class provides a simplified interface for common HTML parsing
    operations used in web scraping.
    """
    
    def __init__(self, html_content: str, parser: str = 'lxml'):
        """
        Initialise the HTML parser with content.
        
        Args:
            html_content: The raw HTML string to parse.
            parser: The parser to use. Defaults to 'lxml' for speed.
                   Other options: 'html.parser', 'html5lib'.
        """
        self.soup = BeautifulSoup(html_content, parser)
        self._html_content = html_content
    
    def find_elements_by_tag(self, tag: str) -> List[BeautifulSoup]:
        """
        Find all elements with a specific HTML tag.
        
        Args:
            tag: The HTML tag to search for (e.g., 'div', 'p', 'a').
            
        Returns:
            List of matching elements.
        """
        return self.soup.find_all(tag)
    
    def find_elements_by_class(self, class_name: str) -> List[BeautifulSoup]:
        """
        Find all elements with a specific CSS class.
        
        Args:
            class_name: The CSS class to search for.
            
        Returns:
            List of matching elements.
        """
        return self.soup.find_all(class_=class_name)
    
    def find_elements_by_id(self, element_id: str) -> Optional[BeautifulSoup]:
        """
        Find an element by its ID attribute.
        
        Args:
            element_id: The ID to search for.
            
        Returns:
            The matching element, or None if not found.
        """
        return self.soup.find(id=element_id)
    
    def find_elements_by_selector(self, selector: str) -> List[BeautifulSoup]:
        """
        Find elements using a CSS selector.
        
        Args:
            selector: A CSS selector string (e.g., 'div.class > p').
            
        Returns:
            List of matching elements.
        """
        return self.soup.select(selector)
    
    def get_all_links(self) -> List[dict]:
        """
        Extract all hyperlinks from the HTML.
        
        Returns:
            List of dictionaries containing 'href' and 'text' keys.
        """
        links = []
        for anchor in self.soup.find_all('a', href=True):
            links.append({
                'href': anchor['href'],
                'text': anchor.get_text(strip=True)
            })
        return links
    
    def get_all_images(self) -> List[dict]:
        """
        Extract all image sources from the HTML.
        
        Returns:
            List of dictionaries containing 'src' and 'alt' keys.
        """
        images = []
        for img in self.soup.find_all('img'):
            images.append({
                'src': img.get('src', ''),
                'alt': img.get('alt', '')
            })
        return images
    
    def get_text_content(self) -> str:
        """
        Get all text content from the HTML, stripping tags.
        
        Returns:
            The plain text content of the page.
        """
        return self.soup.get_text(separator=' ', strip=True)
    
    def get_title(self) -> Optional[str]:
        """
        Extract the page title.
        
        Returns:
            The title text, or None if no title tag exists.
        """
        title_tag = self.soup.find('title')
        return title_tag.get_text(strip=True) if title_tag else None
    
    def get_meta_description(self) -> Optional[str]:
        """
        Extract the meta description from the page.
        
        Returns:
            The meta description content, or None if not found.
        """
        meta = self.soup.find('meta', attrs={'name': 'description'})
        return meta.get('content', '') if meta else None
    
    def get_tables(self) -> List[List[List[str]]]:
        """
        Extract all tables from the HTML.
        
        Returns:
            List of tables, where each table is a list of rows,
            and each row is a list of cell values.
        """
        tables = []
        for table in self.soup.find_all('table'):
            table_data = []
            for row in table.find_all('tr'):
                # Get both header and data cells
                cells = row.find_all(['th', 'td'])
                row_data = [cell.get_text(strip=True) for cell in cells]
                if row_data:  # Only add non-empty rows
                    table_data.append(row_data)
            if table_data:
                tables.append(table_data)
        return tables
