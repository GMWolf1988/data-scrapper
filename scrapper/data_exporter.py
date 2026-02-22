"""
Data Exporter Module
====================
Exports scraped data to various file formats.
Supports CSV, JSON, and Excel exports.
"""

import json
import csv
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

# Pandas is optional but recommended for Excel export
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


class DataExporter:
    """
    Exports scraped data to different file formats.
    
    Supports JSON, CSV, and Excel formats with automatic
    file naming and directory creation.
    """
    
    def __init__(self, output_dir: str = 'output'):
        """
        Initialise the data exporter.
        
        Args:
            output_dir: Directory where exported files will be saved.
        """
        self.output_dir = Path(output_dir)
        self._ensure_output_dir()
    
    def _ensure_output_dir(self) -> None:
        """Create the output directory if it doesn't exist."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def _generate_filename(self, base_name: str, extension: str) -> Path:
        """
        Generate a unique filename with timestamp.
        
        Args:
            base_name: The base name for the file.
            extension: File extension without the dot.
            
        Returns:
            Path object for the generated filename.
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'{base_name}_{timestamp}.{extension}'
        return self.output_dir / filename
    
    def export_to_json(
        self,
        data: Any,
        filename: Optional[str] = None,
        indent: int = 2
    ) -> str:
        """
        Export data to a JSON file.
        
        Args:
            data: The data to export (must be JSON serialisable).
            filename: Optional custom filename. Auto-generated if not provided.
            indent: JSON indentation level for readability.
            
        Returns:
            The path to the created file.
        """
        if filename:
            filepath = self.output_dir / filename
        else:
            filepath = self._generate_filename('scraped_data', 'json')
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
        
        return str(filepath)
    
    def export_to_csv(
        self,
        data: List[Dict[str, Any]],
        filename: Optional[str] = None,
        headers: Optional[List[str]] = None
    ) -> str:
        """
        Export data to a CSV file.
        
        Args:
            data: List of dictionaries to export.
            filename: Optional custom filename. Auto-generated if not provided.
            headers: Optional list of column headers. Inferred from data if not provided.
            
        Returns:
            The path to the created file.
        """
        if not data:
            raise ValueError('Cannot export empty data to CSV')
        
        if filename:
            filepath = self.output_dir / filename
        else:
            filepath = self._generate_filename('scraped_data', 'csv')
        
        # Determine headers from data if not provided
        if headers is None:
            headers = list(data[0].keys()) if data else []
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(data)
        
        return str(filepath)
    
    def export_to_excel(
        self,
        data: List[Dict[str, Any]],
        filename: Optional[str] = None,
        sheet_name: str = 'Scraped Data'
    ) -> str:
        """
        Export data to an Excel file.
        
        Requires pandas to be installed.
        
        Args:
            data: List of dictionaries to export.
            filename: Optional custom filename. Auto-generated if not provided.
            sheet_name: Name of the Excel sheet.
            
        Returns:
            The path to the created file.
            
        Raises:
            ImportError: If pandas is not installed.
        """
        if not PANDAS_AVAILABLE:
            raise ImportError(
                'Pandas is required for Excel export. '
                'Install it with: pip install pandas openpyxl'
            )
        
        if filename:
            filepath = self.output_dir / filename
        else:
            filepath = self._generate_filename('scraped_data', 'xlsx')
        
        df = pd.DataFrame(data)
        df.to_excel(filepath, sheet_name=sheet_name, index=False)
        
        return str(filepath)
    
    def export_links(
        self,
        links: List[Dict[str, str]],
        filename: Optional[str] = None
    ) -> str:
        """
        Export extracted links to a CSV file.
        
        Args:
            links: List of link dictionaries with 'href' and 'text' keys.
            filename: Optional custom filename.
            
        Returns:
            The path to the created file.
        """
        if filename:
            filepath = self.output_dir / filename
        else:
            filepath = self._generate_filename('links', 'csv')
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['href', 'text'])
            writer.writeheader()
            writer.writerows(links)
        
        return str(filepath)
    
    def export_table(
        self,
        table_data: Dict[str, Any],
        filename: Optional[str] = None
    ) -> str:
        """
        Export a single table to CSV.
        
        Args:
            table_data: Dictionary with 'headers' and 'rows' keys.
            filename: Optional custom filename.
            
        Returns:
            The path to the created file.
        """
        if filename:
            filepath = self.output_dir / filename
        else:
            filepath = self._generate_filename('table', 'csv')
        
        headers = table_data.get('headers', [])
        rows = table_data.get('rows', [])
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if headers:
                writer.writerow(headers)
            writer.writerows(rows)
        
        return str(filepath)
    
    def export_text(
        self,
        text: str,
        filename: Optional[str] = None
    ) -> str:
        """
        Export plain text content to a file.
        
        Args:
            text: The text content to save.
            filename: Optional custom filename.
            
        Returns:
            The path to the created file.
        """
        if filename:
            filepath = self.output_dir / filename
        else:
            filepath = self._generate_filename('content', 'txt')
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(text)
        
        return str(filepath)
