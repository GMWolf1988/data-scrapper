"""
Main Window Module
==================
The primary application window for the data scrapper.
Built using Tkinter for cross-platform compatibility.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
import threading

from scrapper import Scrapper, ScrapeResult


class MainWindow:
    """
    Main application window for the data scrapper.
    
    Provides a user-friendly interface for entering URLs,
    selecting scrape options, and viewing/exporting results.
    """
    
    def __init__(self):
        """Initialise the main window and all its components."""
        # Create the main window
        self.root = tk.Tk()
        self.root.title('Data Scrapper')
        self.root.geometry('900x700')
        self.root.minsize(700, 500)
        
        # Initialise the scrapper
        self.scrapper = Scrapper()
        self._current_result: Optional[ScrapeResult] = None
        
        # Set up the UI
        self._setup_styles()
        self._create_widgets()
        self._configure_grid()
    
    def _setup_styles(self) -> None:
        """Configure ttk styles for a modern appearance."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure button style
        style.configure(
            'Primary.TButton',
            padding=10,
            font=('Segoe UI', 10)
        )
        
        # Configure label style
        style.configure(
            'Header.TLabel',
            font=('Segoe UI', 12, 'bold')
        )
    
    def _create_widgets(self) -> None:
        """Create all UI widgets."""
        # Main container
        self.main_frame = ttk.Frame(self.root, padding='10')
        self.main_frame.grid(row=0, column=0, sticky='nsew')
        
        # URL input section
        self._create_url_section()
        
        # Options section
        self._create_options_section()
        
        # Action buttons
        self._create_action_buttons()
        
        # Results section
        self._create_results_section()
        
        # Status bar
        self._create_status_bar()
    
    def _create_url_section(self) -> None:
        """Create the URL input section."""
        url_frame = ttk.LabelFrame(
            self.main_frame,
            text='Target URL',
            padding='10'
        )
        url_frame.grid(row=0, column=0, sticky='ew', pady=(0, 10))
        
        # URL entry
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(
            url_frame,
            textvariable=self.url_var,
            font=('Segoe UI', 10),
            width=70
        )
        self.url_entry.grid(row=0, column=0, padx=(0, 10), sticky='ew')
        
        # Fetch button
        self.fetch_btn = ttk.Button(
            url_frame,
            text='Fetch Page',
            command=self._on_fetch_click,
            style='Primary.TButton'
        )
        self.fetch_btn.grid(row=0, column=1)
        
        # Configure column weights
        url_frame.columnconfigure(0, weight=1)
    
    def _create_options_section(self) -> None:
        """Create the scraping options section."""
        options_frame = ttk.LabelFrame(
            self.main_frame,
            text='Scrape Options',
            padding='10'
        )
        options_frame.grid(row=1, column=0, sticky='ew', pady=(0, 10))
        
        # Scrape type selection
        ttk.Label(options_frame, text='Data to Extract:').grid(
            row=0, column=0, padx=(0, 10)
        )
        
        self.scrape_type = tk.StringVar(value='links')
        scrape_options = [
            ('Links', 'links'),
            ('Images', 'images'),
            ('Tables', 'tables'),
            ('Text', 'text'),
            ('Contacts', 'contacts'),
            ('Custom Selector', 'selector'),
        ]
        
        for idx, (text, value) in enumerate(scrape_options):
            ttk.Radiobutton(
                options_frame,
                text=text,
                value=value,
                variable=self.scrape_type,
                command=self._on_scrape_type_change
            ).grid(row=0, column=idx + 1, padx=5)
        
        # Custom selector input (initially hidden)
        self.selector_frame = ttk.Frame(options_frame)
        self.selector_frame.grid(row=1, column=0, columnspan=7, pady=(10, 0), sticky='ew')
        
        ttk.Label(self.selector_frame, text='CSS Selector:').grid(row=0, column=0, padx=(0, 10))
        
        self.selector_var = tk.StringVar()
        self.selector_entry = ttk.Entry(
            self.selector_frame,
            textvariable=self.selector_var,
            width=50
        )
        self.selector_entry.grid(row=0, column=1, sticky='ew')
        
        # Attribute input
        ttk.Label(self.selector_frame, text='Attribute (optional):').grid(
            row=0, column=2, padx=(20, 10)
        )
        
        self.attribute_var = tk.StringVar()
        self.attribute_entry = ttk.Entry(
            self.selector_frame,
            textvariable=self.attribute_var,
            width=15
        )
        self.attribute_entry.grid(row=0, column=3)
        
        self.selector_frame.columnconfigure(1, weight=1)
        self.selector_frame.grid_remove()  # Initially hidden
    
    def _create_action_buttons(self) -> None:
        """Create the action buttons section."""
        button_frame = ttk.Frame(self.main_frame)
        button_frame.grid(row=2, column=0, pady=10)
        
        # Scrape button
        self.scrape_btn = ttk.Button(
            button_frame,
            text='Start Scraping',
            command=self._on_scrape_click,
            style='Primary.TButton'
        )
        self.scrape_btn.grid(row=0, column=0, padx=5)
        
        # Clear button
        self.clear_btn = ttk.Button(
            button_frame,
            text='Clear Results',
            command=self._on_clear_click
        )
        self.clear_btn.grid(row=0, column=1, padx=5)
        
        # Export buttons
        ttk.Label(button_frame, text='Export as:').grid(row=0, column=2, padx=(20, 5))
        
        self.export_json_btn = ttk.Button(
            button_frame,
            text='JSON',
            command=lambda: self._on_export_click('json')
        )
        self.export_json_btn.grid(row=0, column=3, padx=2)
        
        self.export_csv_btn = ttk.Button(
            button_frame,
            text='CSV',
            command=lambda: self._on_export_click('csv')
        )
        self.export_csv_btn.grid(row=0, column=4, padx=2)
        
        self.export_excel_btn = ttk.Button(
            button_frame,
            text='Excel',
            command=lambda: self._on_export_click('excel')
        )
        self.export_excel_btn.grid(row=0, column=5, padx=2)
    
    def _create_results_section(self) -> None:
        """Create the results display section."""
        results_frame = ttk.LabelFrame(
            self.main_frame,
            text='Results',
            padding='10'
        )
        results_frame.grid(row=3, column=0, sticky='nsew', pady=(0, 10))
        
        # Results text area with scrollbar
        self.results_text = tk.Text(
            results_frame,
            wrap=tk.WORD,
            font=('Consolas', 10),
            height=20
        )
        self.results_text.grid(row=0, column=0, sticky='nsew')
        
        # Vertical scrollbar
        scrollbar = ttk.Scrollbar(
            results_frame,
            orient='vertical',
            command=self.results_text.yview
        )
        scrollbar.grid(row=0, column=1, sticky='ns')
        self.results_text.configure(yscrollcommand=scrollbar.set)
        
        # Configure grid weights
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
    
    def _create_status_bar(self) -> None:
        """Create the status bar at the bottom."""
        self.status_var = tk.StringVar(value='Ready')
        status_bar = ttk.Label(
            self.main_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padding=(5, 2)
        )
        status_bar.grid(row=4, column=0, sticky='ew')
    
    def _configure_grid(self) -> None:
        """Configure the grid layout weights."""
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(3, weight=1)
    
    def _on_scrape_type_change(self) -> None:
        """Handle scrape type radio button changes."""
        if self.scrape_type.get() == 'selector':
            self.selector_frame.grid()
        else:
            self.selector_frame.grid_remove()
    
    def _on_fetch_click(self) -> None:
        """Handle the Fetch Page button click."""
        url = self.url_var.get().strip()
        
        if not url:
            messagebox.showwarning('Warning', 'Please enter a URL.')
            return
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            self.url_var.set(url)
        
        self._set_status('Fetching page...')
        self._enable_buttons(False)
        
        # Run in a thread to prevent UI freezing
        thread = threading.Thread(target=self._fetch_page_async, args=(url,))
        thread.start()
    
    def _fetch_page_async(self, url: str) -> None:
        """Fetch a page asynchronously."""
        result = self.scrapper.fetch_page(url)
        
        # Update UI on the main thread
        self.root.after(0, lambda: self._on_fetch_complete(result))
    
    def _on_fetch_complete(self, result: ScrapeResult) -> None:
        """Handle fetch completion."""
        self._enable_buttons(True)
        
        if result.success:
            self._set_status(f'Page loaded successfully: {result.metadata.get("title", "Unknown")}')
            self._display_message(
                f'Page loaded successfully!\n\n'
                f'Title: {result.metadata.get("title", "N/A")}\n'
                f'Description: {result.metadata.get("description", "N/A")}\n'
                f'Links found: {result.metadata.get("link_count", 0)}\n'
                f'Images found: {result.metadata.get("image_count", 0)}\n\n'
                f'Select a scrape option and click "Start Scraping" to extract data.'
            )
        else:
            self._set_status('Failed to load page')
            messagebox.showerror('Error', result.error_message)
    
    def _on_scrape_click(self) -> None:
        """Handle the Start Scraping button click."""
        url = self.url_var.get().strip()
        
        if not url:
            messagebox.showwarning('Warning', 'Please enter a URL first.')
            return
        
        # Add protocol if missing
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            self.url_var.set(url)
        
        scrape_type = self.scrape_type.get()
        
        self._set_status('Scraping...')
        self._enable_buttons(False)
        
        # Run in a thread to prevent UI freezing
        thread = threading.Thread(
            target=self._scrape_async,
            args=(url, scrape_type)
        )
        thread.start()
    
    def _scrape_async(self, url: str, scrape_type: str) -> None:
        """Perform scraping asynchronously."""
        try:
            if scrape_type == 'links':
                result = self.scrapper.scrape_links(url)
            elif scrape_type == 'images':
                result = self.scrapper.scrape_images(url)
            elif scrape_type == 'tables':
                result = self.scrapper.scrape_tables(url)
            elif scrape_type == 'text':
                result = self.scrapper.scrape_text(url)
            elif scrape_type == 'contacts':
                result = self.scrapper.scrape_contacts(url)
            elif scrape_type == 'selector':
                selector = self.selector_var.get().strip()
                attribute = self.attribute_var.get().strip() or None
                if not selector:
                    self.root.after(0, lambda: messagebox.showwarning(
                        'Warning', 'Please enter a CSS selector.'
                    ))
                    self.root.after(0, lambda: self._enable_buttons(True))
                    return
                result = self.scrapper.scrape_by_selector(selector, url, attribute)
            else:
                result = self.scrapper.scrape_links(url)
            
            # Update UI on the main thread
            self.root.after(0, lambda: self._on_scrape_complete(result))
            
        except Exception as e:
            self.root.after(0, lambda: self._on_scrape_error(str(e)))
    
    def _on_scrape_complete(self, result: ScrapeResult) -> None:
        """Handle scrape completion."""
        self._enable_buttons(True)
        self._current_result = result
        
        if result.success:
            self._set_status('Scraping completed successfully')
            self._display_results(result)
        else:
            self._set_status('Scraping failed')
            messagebox.showerror('Error', result.error_message)
    
    def _on_scrape_error(self, error: str) -> None:
        """Handle scraping errors."""
        self._enable_buttons(True)
        self._set_status('Scraping failed')
        messagebox.showerror('Error', f'An error occurred: {error}')
    
    def _on_clear_click(self) -> None:
        """Handle the Clear Results button click."""
        self.results_text.delete(1.0, tk.END)
        self._current_result = None
        self._set_status('Results cleared')
    
    def _on_export_click(self, format: str) -> None:
        """Handle export button clicks."""
        if not self._current_result:
            messagebox.showwarning('Warning', 'No results to export. Please scrape a page first.')
            return
        
        try:
            filepath = self.scrapper.export_results(self._current_result, format)
            self._set_status(f'Exported to: {filepath}')
            messagebox.showinfo('Success', f'Data exported to:\n{filepath}')
        except Exception as e:
            messagebox.showerror('Error', f'Failed to export: {str(e)}')
    
    def _display_results(self, result: ScrapeResult) -> None:
        """Display scraping results in the text area."""
        self.results_text.delete(1.0, tk.END)
        
        # Format and display the data
        output = f'URL: {result.url}\n'
        output += '=' * 60 + '\n\n'
        
        for key, value in result.data.items():
            output += f'{key.upper()}:\n'
            output += '-' * 40 + '\n'
            
            if isinstance(value, list):
                for idx, item in enumerate(value, 1):
                    if isinstance(item, dict):
                        output += f'\n{idx}.\n'
                        for k, v in item.items():
                            output += f'  {k}: {v}\n'
                    else:
                        output += f'{idx}. {item}\n'
            else:
                output += f'{value}\n'
            
            output += '\n'
        
        self.results_text.insert(tk.END, output)
    
    def _display_message(self, message: str) -> None:
        """Display a message in the results area."""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, message)
    
    def _set_status(self, message: str) -> None:
        """Update the status bar message."""
        self.status_var.set(message)
    
    def _enable_buttons(self, enabled: bool) -> None:
        """Enable or disable action buttons."""
        state = 'normal' if enabled else 'disabled'
        self.fetch_btn.configure(state=state)
        self.scrape_btn.configure(state=state)
        self.export_json_btn.configure(state=state)
        self.export_csv_btn.configure(state=state)
        self.export_excel_btn.configure(state=state)
    
    def run(self) -> None:
        """Start the application main loop."""
        self.root.mainloop()


def main():
    """Entry point for the GUI application."""
    app = MainWindow()
    app.run()


if __name__ == '__main__':
    main()
