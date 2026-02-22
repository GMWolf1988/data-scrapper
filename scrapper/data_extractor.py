"""
Data Extractor Module
=====================
Extracts structured data from parsed HTML content.
Handles different extraction patterns and data normalisation.
"""

import re
from typing import List, Dict, Any, Optional
from scrapper.html_parser import HtmlParser


class DataExtractor:
    """
    Extracts structured data from HTML based on user-defined rules.
    
    This class works with a HtmlParser instance to extract specific
    data points from web pages.
    """
    
    def __init__(self, parser: HtmlParser):
        """
        Initialise the data extractor with a parser.
        
        Args:
            parser: An HtmlParser instance containing the HTML to extract from.
        """
        self.parser = parser
    
    def extract_by_selector(
        self,
        selector: str,
        attribute: Optional[str] = None
    ) -> List[str]:
        """
        Extract data using a CSS selector.
        
        Args:
            selector: CSS selector to find elements.
            attribute: Optional attribute to extract. If None, extracts text.
            
        Returns:
            List of extracted values.
        """
        elements = self.parser.find_elements_by_selector(selector)
        
        if attribute:
            # Extract the specified attribute
            return [
                elem.get(attribute, '')
                for elem in elements
                if elem.get(attribute)
            ]
        else:
            # Extract text content
            return [
                elem.get_text(strip=True)
                for elem in elements
                if elem.get_text(strip=True)
            ]
    
    def extract_by_pattern(self, pattern: str) -> List[str]:
        """
        Extract data using a regular expression pattern.
        
        Args:
            pattern: A regex pattern to match against the page text.
            
        Returns:
            List of all matches found.
        """
        text_content = self.parser.get_text_content()
        return re.findall(pattern, text_content)
    
    def extract_emails(self) -> List[str]:
        """
        Extract all email addresses from the page.
        
        Returns:
            List of unique email addresses found.
        """
        # Standard email regex pattern
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = self.extract_by_pattern(email_pattern)
        
        # Return unique emails only
        return list(set(emails))
    
    def extract_phone_numbers(self) -> List[str]:
        """
        Extract phone numbers from the page.
        
        Supports various UK and international formats.
        
        Returns:
            List of phone numbers found.
        """
        # Pattern for various phone number formats
        phone_pattern = r'''
            (?:
                (?:\+44\s?|0)         # UK country code or leading zero
                (?:\d{2,4}[\s-]?)     # Area code
                (?:\d{3,4}[\s-]?)     # First part
                (?:\d{3,4})           # Second part
            )
            |
            (?:
                \+\d{1,3}[\s-]?       # International code
                (?:\d{2,4}[\s-]?){2,4}  # Number groups
            )
        '''
        
        # Use a simpler pattern for reliability
        simple_pattern = r'(?:\+?\d{1,3}[\s-]?)?\(?\d{2,4}\)?[\s-]?\d{3,4}[\s-]?\d{3,4}'
        return self.extract_by_pattern(simple_pattern)
    
    def extract_prices(self) -> List[Dict[str, Any]]:
        """
        Extract prices from the page.
        
        Supports GBP, EUR, and USD formats.
        
        Returns:
            List of dictionaries with 'value' and 'currency' keys.
        """
        prices = []
        
        # Pattern for prices with currency symbols
        patterns = [
            (r'£(\d+(?:,\d{3})*(?:\.\d{2})?)', 'GBP'),
            (r'\$(\d+(?:,\d{3})*(?:\.\d{2})?)', 'USD'),
            (r'€(\d+(?:,\d{3})*(?:\.\d{2})?)', 'EUR'),
        ]
        
        for pattern, currency in patterns:
            matches = self.extract_by_pattern(pattern)
            for match in matches:
                # Clean up the value
                value = match.replace(',', '')
                try:
                    prices.append({
                        'value': float(value),
                        'currency': currency
                    })
                except ValueError:
                    continue
        
        return prices
    
    def extract_table_data(self) -> List[Dict[str, List[str]]]:
        """
        Extract all table data as structured dictionaries.
        
        Uses the first row as headers if present.
        
        Returns:
            List of dictionaries, one per table.
        """
        tables = self.parser.get_tables()
        result = []
        
        for table in tables:
            if not table:
                continue
            
            # Use first row as headers
            headers = table[0] if table else []
            rows = table[1:] if len(table) > 1 else []
            
            # Create dictionary with headers as keys
            table_dict = {
                'headers': headers,
                'rows': rows
            }
            result.append(table_dict)
        
        return result
    
    def extract_structured_data(
        self,
        fields: Dict[str, str]
    ) -> Dict[str, List[str]]:
        """
        Extract multiple fields using a dictionary of selectors.
        
        Args:
            fields: Dictionary mapping field names to CSS selectors.
            
        Returns:
            Dictionary mapping field names to extracted values.
        """
        result = {}
        for field_name, selector in fields.items():
            result[field_name] = self.extract_by_selector(selector)
        return result
    
    def extract_metadata(self) -> Dict[str, Any]:
        """
        Extract common metadata from the page.
        
        Returns:
            Dictionary containing title, description, and other metadata.
        """
        return {
            'title': self.parser.get_title(),
            'description': self.parser.get_meta_description(),
            'link_count': len(self.parser.get_all_links()),
            'image_count': len(self.parser.get_all_images()),
        }
