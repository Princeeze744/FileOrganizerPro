# main.py - Ultimate Professional File Organizer with Performance Optimizations

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
import json
from pathlib import Path
from datetime import datetime
import psutil
import shutil
import os
import math
from collections import defaultdict
import time

# Modern professional color scheme - No white text on light backgrounds
COLORS = {
    'primary': '#2E86AB',      # Sophisticated blue
    'primary_light': '#48A9A6',
    'primary_dark': '#1C6E8C',
    'secondary': '#A23B72',    # Elegant purple
    'secondary_light': '#C178B6',
    'secondary_dark': '#7A2C5D',
    'accent': '#F18F01',       # Vibrant orange
    'accent_light': '#F9A03F',
    'accent_dark': '#C56C00',
    'success': '#4CAF50',      # Green
    'warning': '#FFC107',      # Amber
    'error': '#F44336',        # Red
    'info': '#2196F3',         # Blue
    'bg_primary': '#2D3047',   # Dark blue-gray
    'bg_secondary': '#424769', # Medium blue-gray
    'bg_tertiary': '#676F9D',  # Light blue-gray
    'text_primary': "#000000", # White
    'text_secondary': "#B31A1A", # Light gray
    'text_muted': "#081E2A",   # Muted blue-gray
    'border_light': '#546E7A',
    'border_dark': '#455A64',
    'card_bg': '#37474F',      # Card background
    'highlight': '#FF6B6B',    # Coral highlight
}

class FileOrganizerPro:
    def __init__(self, root):
        self.root = root
        self.root.title("File Organizer Pro")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        self.root.configure(bg=COLORS['bg_primary'])
        
        # Center the window
        self.center_window()
        
        # Performance optimization flags
        self.is_organizing = False
        self.is_cleaning = False
        self.is_analyzing = False
        
        # Load configuration
        self.config = self.load_config()
        
        # File analysis data
        self.analysis_data = {}
        self.junk_data = {'count': 0, 'size': 0}
        
        # Setup custom styles
        self.setup_styles()
        
        # Create GUI
        self.create_gui()
        
        # Initial updates
        self.update_disk_space()
        
    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def load_config(self, config_path="config_pro.json"):
        """Load configuration from file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Create default config if it doesn't exist
            default_config = {
                "source_directories": [str(Path.home() / "Downloads")],
                "file_categories": {
                    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff", ".heic"],
                    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".csv", ".rtf"],
                    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma"],
                    "Video": [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm", ".m4v", ".mpeg"],
                    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
                    "Programs": [".exe", ".msi", ".dmg", ".pkg", ".deb", ".apk"],
                    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".php", ".rb", ".json", ".xml", ".yml"],
                    "Design": [".psd", ".ai", ".sketch", ".fig", ".xd", ".indd"],
                    "Ebooks": [".epub", ".mobi", ".azw3"],
                    "Databases": [".sql", ".db", ".sqlite", ".mdb"],
                    "Fonts": [".ttf", ".otf", ".woff", ".woff2"],
                    "Shortcuts": [".lnk", ".url", ".desktop"]
                },
                "options": {
                    "create_missing_folders": True,
                    "handle_duplicates": "rename",
                    "log_level": "INFO",
                    "open_folder_after_organizing": False,
                    "show_preview_before_organizing": True,
                    "check_disk_space": True,
                    "enable_junk_cleaner": True,
                    "junk_file_patterns": [".tmp", ".temp", ".log", ".cache", ".dmp", ".chk", ".~", ".crdownload"],
                    "junk_folders": ["Temp", "tmp", "Cache", "Logs", "Trash"],
                    "auto_start": False,
                    "notifications": True,
                    "min_file_size_mb": 0.1,
                    "max_file_age_days": 30
                }
            }
            
            with open(config_path, 'w') as f:
                json.dump(default_config, f, indent=4)
                
            return default_config
        except json.JSONDecodeError as e:
            messagebox.showerror("Error", f"Error parsing configuration file: {e}")
            return None
    
    def setup_styles(self):
        """Setup modern and colorful styles"""
        style = ttk.Style()
        
        # Configure main styles
        style.configure('Main.TFrame', background=COLORS['bg_primary'])
        style.configure('Card.TFrame', background=COLORS['card_bg'], relief='flat', borderwidth=0)
        style.configure('Title.TLabel', background=COLORS['bg_primary'], foreground=COLORS['text_primary'], 
                       font=('Segoe UI', 20, 'bold'))
        style.configure('Subtitle.TLabel', background=COLORS['bg_primary'], foreground=COLORS['text_primary'], 
                       font=('Segoe UI', 14, 'bold'))
        style.configure('Normal.TLabel', background=COLORS['card_bg'], foreground=COLORS['text_primary'], 
                       font=('Segoe UI', 10))
        style.configure('Muted.TLabel', background=COLORS['card_bg'], foreground=COLORS['text_muted'], 
                       font=('Segoe UI', 9))
        
        # Configure buttons
        style.configure('Primary.TButton', background=COLORS['primary'], foreground=COLORS['text_primary'],
                       font=('Segoe UI', 10, 'bold'), borderwidth=0, focuscolor=COLORS['primary'])
        style.map('Primary.TButton', 
                 background=[('active', COLORS['primary_light'])],
                 foreground=[('active', COLORS['text_primary'])]
                 )
        
        style.configure('Secondary.TButton', background=COLORS['secondary'], foreground=COLORS['text_primary'],
                       font=('Segoe UI', 10), borderwidth=0)
        style.map('Secondary.TButton', 
                 background=[('active', COLORS['secondary_light'])],
                 foreground=[('active', COLORS['text_primary'])]
                 )
        
        style.configure('Accent.TButton', background=COLORS['accent'], foreground=COLORS['text_primary'],
                       font=('Segoe UI', 10), borderwidth=0)
        style.map('Accent.TButton', 
                 background=[('active', COLORS['accent_light'])],
                 foreground=[('active', COLORS['text_primary'])]
                 )
        
        # Configure notebook (tabs)
        style.configure('TNotebook', background=COLORS['bg_primary'], borderwidth=0)
        style.configure('TNotebook.Tab', background=COLORS['bg_primary'], foreground=COLORS['text_primary'],
                       font=('Segoe UI', 10, 'bold'), padding=[15, 8], borderwidth=0)
        style.map('TNotebook.Tab', 
                 background=[('selected', COLORS['primary'])],
                 foreground=[('selected', COLORS['text_primary'])]
                 )
        
        # Configure progressbar
        style.configure('Custom.Horizontal.TProgressbar', background=COLORS['primary'], 
                       troughcolor=COLORS['bg_secondary'], borderwidth=0, lightcolor=COLORS['primary'],
                       darkcolor=COLORS['primary'])
        
        # Configure entry and combobox
        style.configure('TEntry', fieldbackground=COLORS['bg_secondary'], foreground=COLORS['text_primary'],
                       borderwidth=1, focusthickness=1, focuscolor=COLORS['primary'])
        style.configure('TCombobox', fieldbackground=COLORS['bg_secondary'], foreground=COLORS['text_primary'],
                       background=COLORS['bg_secondary'], borderwidth=1, focusthickness=1, focuscolor=COLORS['primary'])
    
    def create_gui(self):
        """Create the modern GUI"""
        # Create header
        header_frame = ttk.Frame(self.root, style='Main.TFrame')
        header_frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        # App title with icon
        title_frame = ttk.Frame(header_frame, style='Main.TFrame')
        title_frame.pack(side=tk.LEFT)
        
        title_label = ttk.Label(title_frame, text="📁 File Organizer Pro", style='Title.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Version badge
        version_badge = ttk.Label(title_frame, text="v3.0 Ultimate", style='Muted.TLabel')
        version_badge.pack(side=tk.LEFT, padx=(10, 0), pady=(5, 0))
        
        # Disk space indicator in header
        self.disk_space_header = ttk.Label(header_frame, text="", style='Subtitle.TLabel')
        self.disk_space_header.pack(side=tk.RIGHT)
        
        # Create main notebook (tabs)
        self.notebook = ttk.Notebook(self.root, style='TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create tabs
        self.organize_tab = ttk.Frame(self.notebook, style='Main.TFrame')
        self.analyze_tab = ttk.Frame(self.notebook, style='Main.TFrame')
        self.clean_tab = ttk.Frame(self.notebook, style='Main.TFrame')
        self.settings_tab = ttk.Frame(self.notebook, style='Main.TFrame')
        
        self.notebook.add(self.organize_tab, text="🧩 Organize")
        self.notebook.add(self.analyze_tab, text="📊 Analyze")
        self.notebook.add(self.clean_tab, text="🧹 Clean")
        self.notebook.add(self.settings_tab, text="⚙️ Settings")
        
        # Setup each tab
        self.setup_organize_tab()
        self.setup_analyze_tab()
        self.setup_clean_tab()
        self.setup_settings_tab()
        
        # Status bar
        status_frame = ttk.Frame(self.root, style='Card.TFrame')
        status_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        self.status_label = ttk.Label(status_frame, text="Ready to organize your files", style='Normal.TLabel')
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Progress bar in status
        self.progress = ttk.Progressbar(status_frame, mode='indeterminate', style='Custom.Horizontal.TProgressbar')
        self.progress.pack(side=tk.RIGHT, padx=10, pady=5, fill=tk.X, expand=True)
    
    def setup_organize_tab(self):
        """Setup the organize tab"""
        # Main frame with padding
        main_frame = ttk.Frame(self.organize_tab, style='Main.TFrame')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left panel for controls
        left_frame = ttk.Frame(main_frame, style='Main.TFrame')
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Directory selection card
        dir_card = ttk.Frame(left_frame, style='Card.TFrame')
        dir_card.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(dir_card, text="📁 Folders to Organize", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        
        # Directory listbox with scrollbar
        list_frame = ttk.Frame(dir_card)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        self.dir_listbox = tk.Listbox(list_frame, height=6, bg=COLORS['card_bg'], fg=COLORS['text_primary'],
                                     font=('Segoe UI', 9), selectbackground=COLORS['primary'], 
                                     selectforeground=COLORS['text_primary'], relief='flat', 
                                     highlightthickness=0, borderwidth=0)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.dir_listbox.yview)
        self.dir_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.dir_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Add directories to listbox
        for directory in self.config["source_directories"]:
            self.dir_listbox.insert(tk.END, directory)
        
        # Buttons frame
        btn_frame = ttk.Frame(dir_card)
        btn_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        ttk.Button(btn_frame, text="Add Folder", command=self.add_directory, style='Secondary.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(btn_frame, text="Remove", command=self.remove_directory, style='Secondary.TButton').pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Options card
        options_card = ttk.Frame(left_frame, style='Card.TFrame')
        options_card.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(options_card, text="⚙️ Organization Options", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        
        self.preview_var = tk.BooleanVar(value=self.config["options"].get("show_preview_before_organizing", True))
        ttk.Checkbutton(options_card, text="Show preview before organizing", variable=self.preview_var, 
                       style='Normal.TLabel').pack(anchor=tk.W, padx=15, pady=5)
        
        dup_frame = ttk.Frame(options_card)
        dup_frame.pack(fill=tk.X, padx=15, pady=5)
        ttk.Label(dup_frame, text="Handle duplicates:", style='Normal.TLabel').pack(side=tk.LEFT)
        
        self.handle_duplicates_var = tk.StringVar(value=self.config["options"].get("handle_duplicates", "rename"))
        dup_combo = ttk.Combobox(dup_frame, textvariable=self.handle_duplicates_var, 
                                values=["rename", "skip", "overwrite"], state="readonly", width=12)
        dup_combo.pack(side=tk.RIGHT)
        
        # Action buttons card
        action_card = ttk.Frame(left_frame, style='Card.TFrame')
        action_card.pack(fill=tk.X)
        
        ttk.Label(action_card, text="🎯 Actions", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        
        action_btn_frame = ttk.Frame(action_card)
        action_btn_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        ttk.Button(action_btn_frame, text="Preview", command=self.preview_organization, 
                  style='Secondary.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(action_btn_frame, text="Organize Now", command=self.start_organization, 
                  style='Primary.TButton').pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Right panel for log
        right_frame = ttk.Frame(main_frame, style='Main.TFrame')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        log_card = ttk.Frame(right_frame, style='Card.TFrame')
        log_card.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(log_card, text="📋 Activity Log", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        
        # Log text area with scrollbar
        log_text_frame = ttk.Frame(log_card)
        log_text_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        self.log_text = scrolledtext.ScrolledText(log_text_frame, height=20, bg=COLORS['card_bg'], 
                                                 fg=COLORS['text_primary'], font=('Consolas', 9), 
                                                 relief='flat', borderwidth=0, highlightthickness=0)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.config(state=tk.DISABLED)
    
    def setup_analyze_tab(self):
        """Setup the analyze tab with real functionality"""
        analyze_frame = ttk.Frame(self.analyze_tab, style='Main.TFrame')
        analyze_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ttk.Frame(analyze_frame, style='Main.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(header_frame, text="📊 File Analysis", style='Title.TLabel').pack(side=tk.LEFT)
        ttk.Button(header_frame, text="Refresh Analysis", command=self.analyze_files, 
                  style='Secondary.TButton').pack(side=tk.RIGHT)
        
        # Stats frame
        stats_frame = ttk.Frame(analyze_frame, style='Main.TFrame')
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Stats cards
        stats_card1 = ttk.Frame(stats_frame, style='Card.TFrame')
        stats_card1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        ttk.Label(stats_card1, text="📄 Total Files", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        self.total_files_label = ttk.Label(stats_card1, text="0 files", style='Title.TLabel')
        self.total_files_label.pack(anchor=tk.CENTER, padx=15, pady=(0, 15))
        
        stats_card2 = ttk.Frame(stats_frame, style='Card.TFrame')
        stats_card2.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        ttk.Label(stats_card2, text="💾 Total Size", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        self.total_size_label = ttk.Label(stats_card2, text="0 MB", style='Title.TLabel')
        self.total_size_label.pack(anchor=tk.CENTER, padx=15, pady=(0, 15))
        
        # Analysis details frame
        details_frame = ttk.Frame(analyze_frame, style='Main.TFrame')
        details_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left column - file types
        left_column = ttk.Frame(details_frame, style='Main.TFrame')
        left_column.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # File types card
        types_card = ttk.Frame(left_column, style='Card.TFrame')
        types_card.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(types_card, text="📝 File Types", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        
        # Create a frame with canvas and scrollbar for file types
        types_canvas_frame = ttk.Frame(types_card)
        types_canvas_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        types_canvas = tk.Canvas(types_canvas_frame, bg=COLORS['card_bg'], highlightthickness=0)
        types_scrollbar = ttk.Scrollbar(types_canvas_frame, orient=tk.VERTICAL, command=types_canvas.yview)
        self.types_scrollable_frame = ttk.Frame(types_canvas, style='Card.TFrame')
        
        self.types_scrollable_frame.bind(
            "<Configure>",
            lambda e: types_canvas.configure(scrollregion=types_canvas.bbox("all"))
        )
        
        types_canvas.create_window((0, 0), window=self.types_scrollable_frame, anchor="nw")
        types_canvas.configure(yscrollcommand=types_scrollbar.set)
        
        types_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        types_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Right column - categories
        right_column = ttk.Frame(details_frame, style='Main.TFrame')
        right_column.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Category breakdown card
        category_card = ttk.Frame(right_column, style='Card.TFrame')
        category_card.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(category_card, text="🗂️ Category Breakdown", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        
        # Create a frame with canvas and scrollbar for categories
        category_canvas_frame = ttk.Frame(category_card)
        category_canvas_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        category_canvas = tk.Canvas(category_canvas_frame, bg=COLORS['card_bg'], highlightthickness=0)
        category_scrollbar = ttk.Scrollbar(category_canvas_frame, orient=tk.VERTICAL, command=category_canvas.yview)
        self.category_scrollable_frame = ttk.Frame(category_canvas, style='Card.TFrame')
        
        self.category_scrollable_frame.bind(
            "<Configure>",
            lambda e: category_canvas.configure(scrollregion=category_canvas.bbox("all"))
        )
        
        category_canvas.create_window((0, 0), window=self.category_scrollable_frame, anchor="nw")
        category_canvas.configure(yscrollcommand=category_scrollbar.set)
        
        category_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        category_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def setup_clean_tab(self):
        """Setup the clean tab with real functionality"""
        clean_frame = ttk.Frame(self.clean_tab, style='Main.TFrame')
        clean_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ttk.Frame(clean_frame, style='Main.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(header_frame, text="🧹 Junk File Cleaner", style='Title.TLabel').pack(side=tk.LEFT)
        
        # Stats frame
        stats_frame = ttk.Frame(clean_frame, style='Main.TFrame')
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Stats cards
        stats_card1 = ttk.Frame(stats_frame, style='Card.TFrame')
        stats_card1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        ttk.Label(stats_card1, text="🗑️ Junk Files Found", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        self.junk_count_label = ttk.Label(stats_card1, text="0 files", style='Title.TLabel')
        self.junk_count_label.pack(anchor=tk.CENTER, padx=15, pady=(0, 15))
        
        stats_card2 = ttk.Frame(stats_frame, style='Card.TFrame')
        stats_card2.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        ttk.Label(stats_card2, text="💾 Space to Reclaim", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        self.space_label = ttk.Label(stats_card2, text="0 MB", style='Title.TLabel')
        self.space_label.pack(anchor=tk.CENTER, padx=15, pady=(0, 15))
        
        # Options card
        options_card = ttk.Frame(clean_frame, style='Card.TFrame')
        options_card.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(options_card, text="⚙️ Cleaning Options", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        
        options_grid = ttk.Frame(options_card, style='Card.TFrame')
        options_grid.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # Row 1
        row1 = ttk.Frame(options_grid, style='Card.TFrame')
        row1.pack(fill=tk.X, pady=(0, 10))
        
        self.clean_temp_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(row1, text="Temporary files (.tmp, .temp)", variable=self.clean_temp_var,
                       style='Normal.TLabel').pack(side=tk.LEFT, anchor=tk.W)
        
        self.clean_logs_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(row1, text="Log files (.log)", variable=self.clean_logs_var,
                       style='Normal.TLabel').pack(side=tk.RIGHT, anchor=tk.W)
        
        # Row 2
        row2 = ttk.Frame(options_grid, style='Card.TFrame')
        row2.pack(fill=tk.X, pady=(0, 10))
        
        self.clean_cache_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(row2, text="Cache files (.cache)", variable=self.clean_cache_var,
                       style='Normal.TLabel').pack(side=tk.LEFT, anchor=tk.W)
        
        self.clean_partial_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(row2, text="Partial downloads (.crdownload)", variable=self.clean_partial_var,
                       style='Normal.TLabel').pack(side=tk.RIGHT, anchor=tk.W)
        
        # Row 3
        row3 = ttk.Frame(options_grid, style='Card.TFrame')
        row3.pack(fill=tk.X)
        
        self.clean_empty_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(row3, text="Empty folders", variable=self.clean_empty_var,
                       style='Normal.TLabel').pack(side=tk.LEFT, anchor=tk.W)
        
        # Action button
        action_frame = ttk.Frame(clean_frame, style='Main.TFrame')
        action_frame.pack(fill=tk.X)
        
        ttk.Button(action_frame, text="Scan for Junk Files", command=self.scan_junk_files, 
                  style='Secondary.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(action_frame, text="Clean Now", command=self.clean_junk, 
                  style='Accent.TButton').pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(10, 0))
    
    def setup_settings_tab(self):
        """Setup the settings tab"""
        settings_frame = ttk.Frame(self.settings_tab, style='Main.TFrame')
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        header_frame = ttk.Frame(settings_frame, style='Main.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(header_frame, text="⚙️ Application Settings", style='Title.TLabel').pack(side=tk.LEFT)
        
        # Settings cards
        general_card = ttk.Frame(settings_frame, style='Card.TFrame')
        general_card.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(general_card, text="General Settings", style='Subtitle.TLabel').pack(anchor=tk.W, padx=15, pady=15)
        
        settings_grid = ttk.Frame(general_card, style='Card.TFrame')
        settings_grid.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # Row 1
        row1 = ttk.Frame(settings_grid, style='Card.TFrame')
        row1.pack(fill=tk.X, pady=(0, 10))
        
        self.auto_start_var = tk.BooleanVar(value=self.config["options"].get("auto_start", False))
        ttk.Checkbutton(row1, text="Start with Windows", variable=self.auto_start_var,
                       style='Normal.TLabel').pack(side=tk.LEFT, anchor=tk.W)
        
        self.notifications_var = tk.BooleanVar(value=self.config["options"].get("notifications", True))
        ttk.Checkbutton(row1, text="Show notifications", variable=self.notifications_var,
                       style='Normal.TLabel').pack(side=tk.RIGHT, anchor=tk.W)
        
        # Row 2
        row2 = ttk.Frame(settings_grid, style='Card.TFrame')
        row2.pack(fill=tk.X)
        
        self.auto_organize_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(row2, text="Auto-organize on startup", variable=self.auto_organize_var,
                       style='Normal.TLabel').pack(side=tk.LEFT, anchor=tk.W)
        
        # Save button
        save_frame = ttk.Frame(settings_frame, style='Main.TFrame')
        save_frame.pack(fill=tk.X)
        
        ttk.Button(save_frame, text="Save Settings", command=self.save_settings, 
                  style='Primary.TButton').pack(anchor=tk.CENTER, pady=10)
    
    def add_directory(self):
        """Add a directory to the list"""
        if self.is_organizing or self.is_cleaning or self.is_analyzing:
            messagebox.showwarning("Warning", "Please wait for current operation to complete")
            return
            
        directory = filedialog.askdirectory(title="Select Directory to Organize")
        if directory:
            self.dir_listbox.insert(tk.END, directory)
            self.config["source_directories"].append(directory)
            self.save_config()
            self.log_message(f"Added directory: {directory}")
    
    def remove_directory(self):
        """Remove selected directory from the list"""
        if self.is_organizing or self.is_cleaning or self.is_analyzing:
            messagebox.showwarning("Warning", "Please wait for current operation to complete")
            return
            
        selection = self.dir_listbox.curselection()
        if selection:
            index = selection[0]
            directory = self.dir_listbox.get(index)
            self.dir_listbox.delete(index)
            self.config["source_directories"].remove(directory)
            self.save_config()
            self.log_message(f"Removed directory: {directory}")
    
    def save_config(self):
        """Save configuration to file"""
        # Update config from UI
        self.config["options"]["show_preview_before_organizing"] = self.preview_var.get()
        self.config["options"]["handle_duplicates"] = self.handle_duplicates_var.get()
        self.config["options"]["auto_start"] = self.auto_start_var.get()
        self.config["options"]["notifications"] = self.notifications_var.get()
        
        try:
            with open('config_pro.json', 'w') as f:
                json.dump(self.config, f, indent=4)
            self.log_message("Configuration saved successfully.")
        except Exception as e:
            self.log_message(f"Error saving configuration: {e}", "ERROR")
    
    def log_message(self, message, level="INFO"):
        """Add a message to the log"""
        self.log_text.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        # Color code based on level
        if level == "ERROR":
            tag = "error"
            color = COLORS['error']
        elif level == "WARNING":
            tag = "warning"
            color = COLORS['warning']
        elif level == "SUCCESS":
            tag = "success"
            color = COLORS['success']
        else:
            tag = "info"
            color = COLORS['text_primary']
        
        self.log_text.tag_config(tag, foreground=color)
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n", tag)
        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)
        
        # Update status bar
        self.status_label.config(text=message)
    
    def update_disk_space(self):
        """Update disk space information"""
        if self.config["source_directories"]:
            try:
                disk_info = psutil.disk_usage(self.config["source_directories"][0])
                total_gb = disk_info.total / (1024**3)
                free_gb = disk_info.free / (1024**3)
                used_percent = disk_info.percent
                
                # Color code based on free space
                if free_gb < 5:
                    color = COLORS['error']
                elif free_gb < 10:
                    color = COLORS['warning']
                else:
                    color = COLORS['success']
                
                self.disk_space_header.config(
                    text=f"Free: {free_gb:.1f} GB / {total_gb:.1f} GB ({used_percent}% used)",
                    foreground=color
                )
            except Exception as e:
                self.disk_space_header.config(text="Error getting disk space")
    
    def analyze_files(self, show_results=True):
        """Analyze files in selected directories"""
        if self.is_analyzing:
            messagebox.showwarning("Warning", "Analysis is already in progress")
            return
            
        if show_results:
            self.log_message("Analyzing files...")
        
        # Set analyzing flag
        self.is_analyzing = True
        self.progress.start()
        
        # Start analysis in a separate thread
        thread = threading.Thread(target=self.analyze_files_thread, args=(show_results,))
        thread.daemon = True
        thread.start()
    
    def analyze_files_thread(self, show_results=True):
        """Thread function for analyzing files"""
        try:
            # Simple analysis implementation with performance optimizations
            analysis_data = {
                "total_files": 0,
                "total_size": 0,
                "by_category": {},
                "by_extension": {},
                "large_files": []
            }
            
            # Initialize categories
            for category in self.config["file_categories"]:
                analysis_data["by_category"][category] = {"count": 0, "size": 0}
            
            # Add unknown category
            analysis_data["by_category"]["Unknown"] = {"count": 0, "size": 0}
            
            # Analyze each directory with periodic UI updates
            file_count = 0
            for directory in self.config["source_directories"]:
                dir_path = Path(directory)
                if not dir_path.exists():
                    continue
                
                # Walk through all files in the directory with periodic updates
                for file_path in dir_path.rglob('*'):
                    if not self.is_analyzing:  # Check if we should stop
                        return
                        
                    if file_path.is_file():
                        try:
                            size = file_path.stat().st_size
                            ext = file_path.suffix.lower()
                            
                            analysis_data["total_files"] += 1
                            analysis_data["total_size"] += size
                            file_count += 1
                            
                            # Update UI periodically to prevent freezing
                            if file_count % 100 == 0:
                                self.root.after(0, self.update_analysis_progress, analysis_data)
                            
                            if ext in analysis_data["by_extension"]:
                                analysis_data["by_extension"][ext] += 1
                            else:
                                analysis_data["by_extension"][ext] = 1
                            
                            # Categorize the file
                            categorized = False
                            for category, extensions in self.config["file_categories"].items():
                                if ext in extensions:
                                    analysis_data["by_category"][category]["count"] += 1
                                    analysis_data["by_category"][category]["size"] += size
                                    categorized = True
                                    break
                            
                            if not categorized:
                                analysis_data["by_category"]["Unknown"]["count"] += 1
                                analysis_data["by_category"]["Unknown"]["size"] += size
                            
                            # Track large files (> 100MB)
                            if size > 100 * 1024 * 1024:
                                analysis_data["large_files"].append({
                                    "path": str(file_path),
                                    "size": size,
                                    "name": file_path.name
                                })
                                
                        except (OSError, PermissionError):
                            continue  # Skip files we can't access
            
            self.analysis_data = analysis_data
            
            # Update the UI with results
            self.root.after(0, self.update_analysis_ui)
            
            if show_results:
                self.root.after(0, self.log_message, f"Analysis complete! Found {self.analysis_data['total_files']} files "
                               f"totaling {self.format_size(self.analysis_data['total_size'])}")
                
        except Exception as e:
            self.root.after(0, self.log_message, f"Error during analysis: {e}", "ERROR")
        finally:
            self.root.after(0, self.progress.stop)
            self.is_analyzing = False
    
    def update_analysis_progress(self, analysis_data):
        """Update analysis progress in UI"""
        self.total_files_label.config(text=f"{analysis_data['total_files']} files")
        self.total_size_label.config(text=f"{self.format_size(analysis_data['total_size'])}")
    
    def format_size(self, size_bytes):
        """Format size in bytes to human readable format"""
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        
        return f"{s} {size_names[i]}"
    
    def update_analysis_ui(self):
        """Update the analysis tab with results"""
        # Clear existing UI elements
        for widget in self.types_scrollable_frame.winfo_children():
            widget.destroy()
        
        for widget in self.category_scrollable_frame.winfo_children():
            widget.destroy()
        
        # Update file types (top 15)
        sorted_extensions = sorted(self.analysis_data["by_extension"].items(), 
                                  key=lambda x: x[1], reverse=True)[:15]
        
        for ext, count in sorted_extensions:
            if ext:  # Skip empty extensions
                ttk.Label(self.types_scrollable_frame, text=f"{ext}: {count:,} files", 
                         style='Normal.TLabel').pack(anchor=tk.W, pady=2, padx=5)
        
        # Update category breakdown
        for category, data in self.analysis_data["by_category"].items():
            if data["count"] > 0:
                ttk.Label(self.category_scrollable_frame, 
                         text=f"{category}: {data['count']:,} files ({self.format_size(data['size'])})", 
                         style='Normal.TLabel').pack(anchor=tk.W, pady=2, padx=5)
    
    def preview_organization(self):
        """Preview what files will be organized"""
        if self.is_organizing:
            messagebox.showwarning("Warning", "Organization is already in progress")
            return
            
        self.log_message("Generating organization preview...")
        
        # Simple preview implementation
        preview_data = {
            "total_to_organize": 0,
            "by_category": {}
        }
        
        # Initialize categories
        for category in self.config["file_categories"]:
            preview_data["by_category"][category] = 0
        
        for directory in self.config["source_directories"]:
            dir_path = Path(directory)
            if not dir_path.exists():
                continue
            
            for file_path in dir_path.iterdir():
                if file_path.is_file() and file_path.suffix != ".log":
                    ext = file_path.suffix.lower()
                    
                    # Check if file matches any category
                    for category, extensions in self.config["file_categories"].items():
                        if ext in extensions:
                            preview_data["total_to_organize"] += 1
                            preview_data["by_category"][category] += 1
                            break
        
        # Show preview results
        if preview_data["total_to_organize"] > 0:
            self.log_message(f"Preview: {preview_data['total_to_organize']} files would be organized")
            for category, count in preview_data["by_category"].items():
                if count > 0:
                    self.log_message(f"  - {category}: {count} files")
        else:
            self.log_message("All files are already organized!", "SUCCESS")
    
    def start_organization(self):
        """Start the file organization process"""
        if self.is_organizing:
            messagebox.showwarning("Warning", "Organization is already in progress")
            return
            
        if not self.config["source_directories"]:
            messagebox.showwarning("Warning", "Please add at least one directory to organize.")
            return
        
        # Update config from UI
        self.save_config()
        
        # Start organization in a separate thread
        self.is_organizing = True
        self.progress.start()
        self.log_message("Starting file organization...")
        
        thread = threading.Thread(target=self.organize_files_thread)
        thread.daemon = True
        thread.start()
    
    def organize_files_thread(self):
        """Thread function for organizing files"""
        try:
            total_files = 0
            total_skipped = 0
            
            for directory in self.config["source_directories"]:
                if not self.is_organizing:  # Check if we should stop
                    break
                    
                files_organized, files_skipped = self.organize_directory(directory)
                total_files += files_organized
                total_skipped += files_skipped
            
            if total_files > 0:
                self.root.after(0, self.log_message, f"Organization complete! {total_files} files were organized.")
            else:
                self.root.after(0, self.log_message, "All files are already organized!", "SUCCESS")
            
            if total_skipped > 0:
                self.root.after(0, self.log_message, f"{total_skipped} files were already organized and skipped.")
            
            # Refresh analysis after organization
            self.root.after(0, self.analyze_files, False)
            
        except Exception as e:
            self.root.after(0, self.log_message, f"Error during organization: {e}", "ERROR")
        finally:
            self.root.after(0, self.progress.stop)
            self.is_organizing = False
            self.root.after(0, self.update_disk_space)
    
    def organize_directory(self, directory):
        """Organize files in a directory"""
        source_path = Path(directory)
        if not source_path.exists():
            self.root.after(0, self.log_message, f"The folder '{directory}' does not exist!", "ERROR")
            return 0, 0
        
        # Create category folders
        for category in self.config["file_categories"]:
            (source_path / category).mkdir(exist_ok=True)
        
        # Get all files in the source directory
        files_organized = 0
        files_skipped = 0
        
        for file_path in source_path.iterdir():
            if not self.is_organizing:  # Check if we should stop
                break
                
            # Only process files
            if file_path.is_file():
                # Skip log files
                if file_path.suffix == ".log":
                    continue
                
                # Check if file is already organized (in a category folder)
                parent_name = file_path.parent.name
                file_suffix = file_path.suffix.lower()
                
                if parent_name in self.config["file_categories"]:
                    if file_suffix in self.config["file_categories"][parent_name]:
                        files_skipped += 1
                        self.root.after(0, self.log_message, f"Skipped: {file_path.name} (already organized)")
                        continue
                
                # Find the right category for this file
                moved = False
                
                for category, extensions in self.config["file_categories"].items():
                    if file_suffix in extensions:
                        destination = source_path / category / file_path.name
                        
                        # Handle duplicates based on config
                        duplicate_handling = self.config["options"].get("handle_duplicates", "rename")
                        if destination.exists():
                            if duplicate_handling == "rename":
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                new_name = f"{file_path.stem}_{timestamp}{file_suffix}"
                                destination = source_path / category / new_name
                                shutil.move(str(file_path), str(destination))
                                self.root.after(0, self.log_message, f"Moved with new name: {file_path.name} -> {category}/{new_name}")
                            elif duplicate_handling == "skip":
                                self.root.after(0, self.log_message, f"Skipped: {file_path.name} (duplicate in {category})")
                                continue
                            else:  # overwrite
                                destination.unlink()  # Remove existing file
                                shutil.move(str(file_path), str(destination))
                                self.root.after(0, self.log_message, f"Overwritten: {file_path.name} -> {category}/")
                        else:
                            shutil.move(str(file_path), str(destination))
                            self.root.after(0, self.log_message, f"Moved: {file_path.name} -> {category}/")
                        
                        moved = True
                        files_organized += 1
                        break
                
                # If the file type doesn't match any category, leave it alone
                if not moved:
                    self.root.after(0, self.log_message, f"Left alone: {file_path.name} (unknown type)")
        
        return files_organized, files_skipped
    
    def scan_junk_files(self):
        """Scan for junk files"""
        if self.is_cleaning:
            messagebox.showwarning("Warning", "Cleaning is already in progress")
            return
            
        self.log_message("Scanning for junk files...")
        
        # Start scanning in a separate thread
        self.is_cleaning = True
        self.progress.start()
        
        thread = threading.Thread(target=self.scan_junk_thread)
        thread.daemon = True
        thread.start()
    
    def scan_junk_thread(self):
        """Thread function for scanning junk files"""
        try:
            total_junk = 0
            total_size = 0
            
            for directory in self.config["source_directories"]:
                if not self.is_cleaning:  # Check if we should stop
                    break
                    
                junk_count, junk_size = self.scan_directory_for_junk(directory)
                total_junk += junk_count
                total_size += junk_size
            
            # Update UI with results
            self.junk_data = {
                "count": total_junk,
                "size": total_size
            }
            
            self.root.after(0, self.junk_count_label.config, {"text": f"{total_junk} files"})
            self.root.after(0, self.space_label.config, {"text": f"{total_size / (1024*1024):.1f} MB"})
            
            if total_junk > 0:
                self.root.after(0, self.log_message, f"Scan complete! Found {total_junk} junk files totaling {total_size / (1024*1024):.1f} MB")
            else:
                self.root.after(0, self.log_message, "No junk files found!", "SUCCESS")
                
        except Exception as e:
            self.root.after(0, self.log_message, f"Error during scan: {e}", "ERROR")
        finally:
            self.root.after(0, self.progress.stop)
            self.is_cleaning = False
    
    def scan_directory_for_junk(self, directory):
        """Scan a directory for junk files"""
        junk_patterns = self.config["options"].get("junk_file_patterns", [])
        junk_count = 0
        junk_size = 0
        
        dir_path = Path(directory)
        if not dir_path.exists():
            return 0, 0
        
        # Scan files matching junk patterns with periodic UI updates
        file_count = 0
        for file_path in dir_path.rglob('*'):
            if not self.is_cleaning:  # Check if we should stop
                break
                
            if file_path.is_file():
                try:
                    if any(file_path.name.lower().endswith(pattern) for pattern in junk_patterns):
                        size = file_path.stat().st_size
                        junk_count += 1
                        junk_size += size
                        file_count += 1
                        
                        # Update UI periodically to prevent freezing
                        if file_count % 100 == 0:
                            self.root.after(0, self.junk_count_label.config, {"text": f"{junk_count} files"})
                            self.root.after(0, self.space_label.config, {"text": f"{junk_size / (1024*1024):.1f} MB"})
                except (OSError, PermissionError):
                    continue  # Skip files we can't access
        
        return junk_count, junk_size
    
    def clean_junk(self):
        """Clean junk files"""
        if self.is_cleaning:
            messagebox.showwarning("Warning", "Cleaning is already in progress")
            return
            
        self.log_message("Cleaning junk files...")
        
        # Start cleaning in a separate thread
        self.is_cleaning = True
        self.progress.start()
        
        thread = threading.Thread(target=self.clean_junk_thread)
        thread.daemon = True
        thread.start()
    
    def clean_junk_thread(self):
        """Thread function for cleaning junk files"""
        try:
            total_deleted = 0
            total_freed = 0
            
            for directory in self.config["source_directories"]:
                if not self.is_cleaning:  # Check if we should stop
                    break
                    
                deleted, freed = self.clean_directory_junk(directory)
                total_deleted += deleted
                total_freed += freed
            
            total_freed_mb = total_freed / (1024*1024)
            
            if total_deleted > 0:
                self.root.after(0, self.log_message, f"Junk cleaning complete! Deleted {total_deleted} items, freed {total_freed_mb:.1f} MB", "SUCCESS")
            else:
                self.root.after(0, self.log_message, "No junk files to clean!", "SUCCESS")
            
            # Update UI
            self.root.after(0, self.junk_count_label.config, {"text": "0 files"})
            self.root.after(0, self.space_label.config, {"text": "0 MB"})
            
            # Refresh analysis after cleaning
            self.root.after(0, self.analyze_files, False)
            
        except Exception as e:
            self.root.after(0, self.log_message, f"Error during junk cleaning: {e}", "ERROR")
        finally:
            self.root.after(0, self.progress.stop)
            self.is_cleaning = False
            self.root.after(0, self.update_disk_space)
    
    def clean_directory_junk(self, directory):
        """Clean junk files in a directory"""
        junk_patterns = self.config["options"].get("junk_file_patterns", [])
        deleted = 0
        freed = 0
        
        dir_path = Path(directory)
        if not dir_path.exists():
            return 0, 0
        
        # Clean files matching junk patterns with periodic UI updates
        file_count = 0
        for file_path in dir_path.rglob('*'):
            if not self.is_cleaning:  # Check if we should stop
                break
                
            if file_path.is_file():
                try:
                    if any(file_path.name.lower().endswith(pattern) for pattern in junk_patterns):
                        size = file_path.stat().st_size
                        file_path.unlink()
                        deleted += 1
                        freed += size
                        file_count += 1
                        
                        # Update UI periodically to prevent freezing
                        if file_count % 50 == 0:
                            self.root.after(0, self.log_message, f"Cleaned {deleted} junk files so far...")
                        
                except (OSError, PermissionError):
                    continue  # Skip files we can't access
        
        return deleted, freed
    
    def save_settings(self):
        """Save application settings"""
        self.save_config()
        self.log_message("Settings saved successfully.", "SUCCESS")
        messagebox.showinfo("Success", "Your settings have been saved.")

if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerPro(root)
    root.mainloop()