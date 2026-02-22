"""
Data Exporter Tests
===================
Unit tests for the data exporter module.
"""

import pytest
import json
import csv
import os
import tempfile
from pathlib import Path

from scrapper.data_exporter import DataExporter


class TestDataExporter:
    """Tests for the DataExporter class."""
    
    @pytest.fixture
    def exporter(self, tmp_path):
        """Create an exporter instance with a temporary directory."""
        return DataExporter(output_dir=str(tmp_path))
    
    @pytest.fixture
    def sample_data(self):
        """Sample data for export tests."""
        return [
            {'name': 'Alice', 'age': 30, 'city': 'London'},
            {'name': 'Bob', 'age': 25, 'city': 'Manchester'},
            {'name': 'Charlie', 'age': 35, 'city': 'Birmingham'},
        ]
    
    def test_output_directory_created(self, tmp_path):
        """Verify output directory is created if it doesn't exist."""
        new_dir = tmp_path / 'new_output'
        exporter = DataExporter(output_dir=str(new_dir))
        
        assert new_dir.exists()
    
    def test_export_to_json(self, exporter, sample_data, tmp_path):
        """Verify JSON export creates valid JSON file."""
        filepath = exporter.export_to_json(sample_data)
        
        assert os.path.exists(filepath)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            loaded_data = json.load(f)
        
        assert loaded_data == sample_data
    
    def test_export_to_json_custom_filename(self, exporter, sample_data, tmp_path):
        """Verify custom filename is used when provided."""
        filepath = exporter.export_to_json(sample_data, filename='custom.json')
        
        assert filepath.endswith('custom.json')
    
    def test_export_to_json_indent(self, exporter, tmp_path):
        """Verify JSON indentation is applied."""
        data = {'key': 'value'}
        filepath = exporter.export_to_json(data, indent=4)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Indented JSON should contain newlines
        assert '\n' in content
    
    def test_export_to_csv(self, exporter, sample_data, tmp_path):
        """Verify CSV export creates valid CSV file."""
        filepath = exporter.export_to_csv(sample_data)
        
        assert os.path.exists(filepath)
        
        with open(filepath, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 3
        assert rows[0]['name'] == 'Alice'
        assert rows[0]['age'] == '30'  # CSV stores as strings
    
    def test_export_to_csv_custom_headers(self, exporter, tmp_path):
        """Verify custom headers are used when provided."""
        # Use data that only has the headers we specify
        data = [
            {'name': 'Alice', 'city': 'London'},
            {'name': 'Bob', 'city': 'Manchester'},
        ]
        
        filepath = exporter.export_to_csv(
            data,
            headers=['name', 'city']
        )
        
        with open(filepath, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            header_row = next(reader)
        
        assert 'name' in header_row
        assert 'city' in header_row
    
    def test_export_to_csv_empty_data_raises(self, exporter):
        """Verify exporting empty data raises an error."""
        with pytest.raises(ValueError, match='empty'):
            exporter.export_to_csv([])
    
    def test_export_links(self, exporter, tmp_path):
        """Verify links export works correctly."""
        links = [
            {'href': '/page1', 'text': 'Page One'},
            {'href': '/page2', 'text': 'Page Two'},
        ]
        
        filepath = exporter.export_links(links)
        
        assert os.path.exists(filepath)
        
        with open(filepath, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 2
        assert rows[0]['href'] == '/page1'
    
    def test_export_table(self, exporter, tmp_path):
        """Verify table export works correctly."""
        table_data = {
            'headers': ['Col1', 'Col2', 'Col3'],
            'rows': [
                ['A', 'B', 'C'],
                ['D', 'E', 'F'],
            ]
        }
        
        filepath = exporter.export_table(table_data)
        
        assert os.path.exists(filepath)
        
        with open(filepath, 'r', newline='', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = list(reader)
        
        assert rows[0] == ['Col1', 'Col2', 'Col3']
        assert rows[1] == ['A', 'B', 'C']
    
    def test_export_text(self, exporter, tmp_path):
        """Verify text export works correctly."""
        text = 'This is some sample text content.\nWith multiple lines.'
        
        filepath = exporter.export_text(text)
        
        assert os.path.exists(filepath)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        assert content == text
    
    def test_filename_includes_timestamp(self, exporter, tmp_path):
        """Verify auto-generated filenames include timestamps."""
        filepath = exporter.export_to_json({'test': 'data'})
        filename = os.path.basename(filepath)
        
        # Filename should contain underscore-separated timestamp
        parts = filename.split('_')
        assert len(parts) >= 2  # Should have base name and timestamp parts
    
    def test_unicode_handling(self, exporter, tmp_path):
        """Verify unicode characters are handled correctly."""
        data = [
            {'name': 'Café', 'city': 'Zürich'},
            {'name': '日本語', 'city': '東京'},
        ]
        
        filepath = exporter.export_to_json(data)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
        
        assert loaded[0]['name'] == 'Café'
        assert loaded[1]['name'] == '日本語'


class TestDataExporterExcel:
    """Tests for Excel export functionality."""
    
    @pytest.fixture
    def exporter(self, tmp_path):
        """Create an exporter instance."""
        return DataExporter(output_dir=str(tmp_path))
    
    def test_export_to_excel_requires_pandas(self, exporter):
        """Test Excel export behaviour based on pandas availability."""
        try:
            import pandas as pd
            # If pandas is available, export should work
            data = [{'name': 'Test', 'value': 123}]
            filepath = exporter.export_to_excel(data)
            assert filepath.endswith('.xlsx')
            assert os.path.exists(filepath)
        except ImportError:
            # If pandas is not available, should raise ImportError
            with pytest.raises(ImportError):
                exporter.export_to_excel([{'name': 'Test'}])
