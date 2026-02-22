"""
HTTP Client Module
==================
Handles all HTTP requests for web scraping.
Provides a clean interface for fetching web pages with proper error handling.
"""

import requests
from typing import Optional, Dict
from dataclasses import dataclass


@dataclass
class HttpResponse:
    """
    Data class to hold HTTP response information.
    
    Attributes:
        content: The raw HTML content of the response.
        status_code: The HTTP status code returned.
        url: The final URL after any redirects.
        success: Whether the request was successful.
        error_message: Any error message if the request failed.
    """
    content: str
    status_code: int
    url: str
    success: bool
    error_message: Optional[str] = None


class HttpClient:
    """
    A simple HTTP client for fetching web pages.
    
    This class wraps the requests library to provide a cleaner interface
    with sensible defaults for web scraping tasks.
    """
    
    # Default headers to mimic a real browser
    DEFAULT_HEADERS = {
        'User-Agent': (
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/91.0.4472.124 Safari/537.36'
        ),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-GB,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
    }
    
    def __init__(
        self,
        timeout: int = 30,
        headers: Optional[Dict[str, str]] = None
    ):
        """
        Initialise the HTTP client.
        
        Args:
            timeout: Request timeout in seconds. Defaults to 30.
            headers: Custom headers to use. Merges with defaults if provided.
        """
        self.timeout = timeout
        self.headers = {**self.DEFAULT_HEADERS}
        
        # Merge custom headers if provided
        if headers:
            self.headers.update(headers)
    
    def fetch(self, url: str) -> HttpResponse:
        """
        Fetch a web page from the given URL.
        
        Args:
            url: The URL to fetch.
            
        Returns:
            HttpResponse: An object containing the response data.
        """
        try:
            # Validate the URL format
            if not self._is_valid_url(url):
                return HttpResponse(
                    content='',
                    status_code=0,
                    url=url,
                    success=False,
                    error_message='Invalid URL format. Please include http:// or https://'
                )
            
            # Make the GET request
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout,
                allow_redirects=True
            )
            
            # Check if the request was successful
            response.raise_for_status()
            
            return HttpResponse(
                content=response.text,
                status_code=response.status_code,
                url=response.url,
                success=True
            )
            
        except requests.exceptions.Timeout:
            return HttpResponse(
                content='',
                status_code=0,
                url=url,
                success=False,
                error_message=f'Request timed out after {self.timeout} seconds'
            )
            
        except requests.exceptions.ConnectionError:
            return HttpResponse(
                content='',
                status_code=0,
                url=url,
                success=False,
                error_message='Failed to connect. Please check the URL and your internet connection.'
            )
            
        except requests.exceptions.HTTPError as e:
            return HttpResponse(
                content='',
                status_code=e.response.status_code if e.response else 0,
                url=url,
                success=False,
                error_message=f'HTTP Error: {e.response.status_code if e.response else "Unknown"}'
            )
            
        except requests.exceptions.RequestException as e:
            return HttpResponse(
                content='',
                status_code=0,
                url=url,
                success=False,
                error_message=f'Request failed: {str(e)}'
            )
    
    def _is_valid_url(self, url: str) -> bool:
        """
        Check if a URL has a valid format.
        
        Args:
            url: The URL to validate.
            
        Returns:
            bool: True if the URL is valid, False otherwise.
        """
        return url.startswith(('http://', 'https://'))
