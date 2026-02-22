"""
HTTP Client Tests
=================
Unit tests for the HTTP client module.
"""

import pytest
from unittest.mock import Mock, patch
import requests

from scrapper.http_client import HttpClient, HttpResponse


class TestHttpResponse:
    """Tests for the HttpResponse data class."""
    
    def test_successful_response(self):
        """Verify a successful response is created correctly."""
        response = HttpResponse(
            content='<html></html>',
            status_code=200,
            url='https://example.com',
            success=True
        )
        
        assert response.content == '<html></html>'
        assert response.status_code == 200
        assert response.url == 'https://example.com'
        assert response.success is True
        assert response.error_message is None
    
    def test_failed_response(self):
        """Verify an error response is created correctly."""
        response = HttpResponse(
            content='',
            status_code=404,
            url='https://example.com/notfound',
            success=False,
            error_message='Page not found'
        )
        
        assert response.content == ''
        assert response.status_code == 404
        assert response.success is False
        assert response.error_message == 'Page not found'


class TestHttpClient:
    """Tests for the HttpClient class."""
    
    def test_default_headers_are_set(self):
        """Verify default headers are applied to the client."""
        client = HttpClient()
        
        assert 'User-Agent' in client.headers
        assert 'Accept' in client.headers
        assert 'Accept-Language' in client.headers
    
    def test_custom_headers_merge_with_defaults(self):
        """Verify custom headers are merged with defaults."""
        custom_headers = {'X-Custom-Header': 'test-value'}
        client = HttpClient(headers=custom_headers)
        
        # Check custom header is present
        assert client.headers['X-Custom-Header'] == 'test-value'
        # Check defaults are still present
        assert 'User-Agent' in client.headers
    
    def test_custom_timeout(self):
        """Verify custom timeout is applied."""
        client = HttpClient(timeout=60)
        assert client.timeout == 60
    
    def test_invalid_url_returns_error(self):
        """Verify invalid URLs are rejected."""
        client = HttpClient()
        result = client.fetch('invalid-url-without-protocol')
        
        assert result.success is False
        assert 'Invalid URL' in result.error_message
    
    def test_url_validation(self):
        """Verify URL validation works for various formats."""
        client = HttpClient()
        
        # Valid URLs
        assert client._is_valid_url('http://example.com')
        assert client._is_valid_url('https://example.com')
        
        # Invalid URLs
        assert not client._is_valid_url('example.com')
        assert not client._is_valid_url('ftp://example.com')
        assert not client._is_valid_url('')
    
    @patch('requests.get')
    def test_successful_fetch(self, mock_get):
        """Verify successful page fetch returns correct data."""
        # Configure the mock
        mock_response = Mock()
        mock_response.text = '<html><body>Test</body></html>'
        mock_response.status_code = 200
        mock_response.url = 'https://example.com'
        mock_get.return_value = mock_response
        
        client = HttpClient()
        result = client.fetch('https://example.com')
        
        assert result.success is True
        assert result.content == '<html><body>Test</body></html>'
        assert result.status_code == 200
    
    @patch('requests.get')
    def test_timeout_handling(self, mock_get):
        """Verify timeout errors are handled gracefully."""
        mock_get.side_effect = requests.exceptions.Timeout()
        
        client = HttpClient(timeout=10)
        result = client.fetch('https://example.com')
        
        assert result.success is False
        assert 'timed out' in result.error_message.lower()
    
    @patch('requests.get')
    def test_connection_error_handling(self, mock_get):
        """Verify connection errors are handled gracefully."""
        mock_get.side_effect = requests.exceptions.ConnectionError()
        
        client = HttpClient()
        result = client.fetch('https://example.com')
        
        assert result.success is False
        assert 'connect' in result.error_message.lower()
    
    @patch('requests.get')
    def test_http_error_handling(self, mock_get):
        """Verify HTTP errors are handled gracefully."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
            response=mock_response
        )
        mock_get.return_value = mock_response
        
        client = HttpClient()
        result = client.fetch('https://example.com/notfound')
        
        assert result.success is False
        assert '404' in result.error_message
