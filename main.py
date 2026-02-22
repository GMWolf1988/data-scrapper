#!/usr/bin/env python3
"""
Data Scrapper Application
=========================
Entry point for the data scrapper application.
Run this file to launch the GUI.

Usage:
    python main.py          - Launch the GUI
    python main.py --cli    - Use command line interface
"""

import sys
import argparse

from ui.main_window import MainWindow
from scrapper import Scrapper


def run_gui():
    """Launch the graphical user interface."""
    app = MainWindow()
    app.run()


def run_cli(args):
    """Run the scrapper in command line mode."""
    scrapper = Scrapper(output_dir=args.output)
    
    print(f'Scraping {args.url}...')
    
    # Determine scrape type
    if args.type == 'links':
        result = scrapper.scrape_links(args.url)
    elif args.type == 'images':
        result = scrapper.scrape_images(args.url)
    elif args.type == 'tables':
        result = scrapper.scrape_tables(args.url)
    elif args.type == 'text':
        result = scrapper.scrape_text(args.url)
    elif args.type == 'contacts':
        result = scrapper.scrape_contacts(args.url)
    else:
        result = scrapper.scrape_links(args.url)
    
    if not result.success:
        print(f'Error: {result.error_message}')
        sys.exit(1)
    
    # Display results
    print(f'\nResults from: {result.url}')
    print('=' * 50)
    
    for key, value in result.data.items():
        print(f'\n{key.upper()}:')
        if isinstance(value, list):
            for idx, item in enumerate(value[:10], 1):  # Show first 10
                print(f'  {idx}. {item}')
            if len(value) > 10:
                print(f'  ... and {len(value) - 10} more')
        else:
            print(f'  {value[:500]}...' if len(str(value)) > 500 else f'  {value}')
    
    # Export if requested
    if args.export:
        filepath = scrapper.export_results(result, args.format)
        print(f'\nExported to: {filepath}')


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Data Scrapper - A simple web scraping tool'
    )
    
    parser.add_argument(
        '--cli',
        action='store_true',
        help='Run in command line mode instead of GUI'
    )
    
    parser.add_argument(
        '--url',
        type=str,
        help='URL to scrape (required in CLI mode)'
    )
    
    parser.add_argument(
        '--type',
        type=str,
        choices=['links', 'images', 'tables', 'text', 'contacts'],
        default='links',
        help='Type of data to scrape (default: links)'
    )
    
    parser.add_argument(
        '--export',
        action='store_true',
        help='Export results to file'
    )
    
    parser.add_argument(
        '--format',
        type=str,
        choices=['json', 'csv', 'excel'],
        default='json',
        help='Export format (default: json)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='output',
        help='Output directory for exported files (default: output)'
    )
    
    args = parser.parse_args()
    
    if args.cli:
        if not args.url:
            parser.error('--url is required when using --cli mode')
        run_cli(args)
    else:
        run_gui()


if __name__ == '__main__':
    main()
