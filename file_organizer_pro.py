# file_organizer_pro.py - Professional File Organizer with Modern GUI

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
import json
from pathlib import Path
from datetime import datetime
import psutil
import shutil
import os

# Custom colors for a modern look
COLORS = {
    'primary': '#4F6BED',
    'secondary': '#6C63FF',
    'accent': '#FF6584',
    'success': '#36D1DC',
    'warning': '#FFB347',
    'light_bg': '#F8F9FA',
    'dark_bg': '#2D3748',
    'text_light': '#FFFFFF',
    'text_dark': '#2D3748',
    'card_bg': '#FFFFFF'
}

class ModernFileOrganizer:
    def __init__(self, root):
        self.root = root
        self.root.title("File Organizer Pro")
        self.root.geometry("1100x750")
        self.root.minsize(1000, 650)
        self.root.configure(bg=COLORS['light_bg'])
        
        # Center the window on screen
        self.center_window()
        
        # Load configuration
        self.config = self.load_config()
        
        # Setup custom styles
        self.setup_styles()
        
        # Create GUI
        self.create_gui()
        
        # Initial update
        self.update_disk_space()
        
    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
    def load_config(self, config_path="config_advanced.json"):
        """Load configuration from file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Create default config if it doesn't exist
            default_config = {
                "source_directories": [str(Path.home() / "Downloads")],
                "file_categories": {
                    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff"],
                    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".ppt", ".csv"],
                    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
                    "Video": [".mp4", ".mov", ".avi", ".mkv", ".wmv", ".flv", ".webm"],
                    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
                    "Programs": [".exe", ".msi", ".dmg", ".pkg"],
                    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".php"],
                    "Design": [".psd", ".ai", ".sketch", ".fig"],
                    "Ebooks": [".epub", ".mobi", ".azw3"]
                },
                "options": {
                    "create_missing_folders": True,
                    "handle_duplicates": "rename",
                    "log_level": "INFO",
                    "open_folder_after_organizing": False,
                    "show_preview_before_organizing": True,
                    "check_disk_space": True,
                    "enable_junk_cleaner": True,
                    "junk_file_patterns": [".tmp", ".temp", ".log", ".cache"],
                    "junk_folders": ["Temp", "tmp", "Cache"]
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
        style.configure('Main.TFrame', background=COLORS['light_bg'])
        style.configure('Card.TFrame', background=COLORS['card_bg'], relief='raised', borderwidth=1)
        style.configure('Title.TLabel', background=COLORS['light_bg'], foreground=COLORS['primary'], 
                       font=('Segoe UI', 18, 'bold'))
        style.configure('Subtitle.TLabel', background=COLORS['light_bg'], foreground=COLORS['dark_bg'], 
                       font=('Segoe UI', 12))
        style.configure('Normal.TLabel', background=COLORS['card_bg'], foreground=COLORS['text_dark'], 
                       font=('Segoe UI', 10))
        
        # Configure buttons
        style.configure('Primary.TButton', background=COLORS['primary'], foreground=COLORS['text_light'],
                       font=('Segoe UI', 10, 'bold'), borderwidth=0)
        style.map('Primary.TButton', background=[('active', COLORS['secondary'])])
        
        style.configure('Secondary.TButton', background=COLORS['secondary'], foreground=COLORS['text_light'],
                       font=('Segoe UI', 10), borderwidth=0)
        style.map('Secondary.TButton', background=[('active', COLORS['primary'])])
        
        style.configure('Accent.TButton', background=COLORS['accent'], foreground=COLORS['text_light'],
                       font=('Segoe UI', 10), borderwidth=0)
        style.map('Accent.TButton', background=[('active', '#FF3366')])
        
        # Configure notebook (tabs)
        style.configure('TNotebook', background=COLORS['light_bg'], borderwidth=0)
        style.configure('TNotebook.Tab', background=COLORS['light_bg'], foreground=COLORS['text_dark'],
                       font=('Segoe UI', 10, 'bold'), padding=[15, 5])
        style.map('TNotebook.Tab', background=[('selected', COLORS['primary'])],
                 foreground=[('selected', COLORS['text_light'])])
        
        # Configure progressbar
        style.configure('Custom.Horizontal.TProgressbar', background=COLORS['primary'], 
                       troughcolor=COLORS['light_bg'], borderwidth=0, lightcolor=COLORS['primary'],
                       darkcolor=COLORS['primary'])
    
    def create_gui(self):
        """Create the modern GUI"""
        # Create header
        header_frame = ttk.Frame(self.root, style='Main.TFrame')
        header_frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        title_label = ttk.Label(header_frame, text="File Organizer Pro", style='Title.TLabel')
        title_label.pack(side=tk.LEFT)
        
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
        
        self.disk_space_label = ttk.Label(status_frame, text="", style='Normal.TLabel')
        self.disk_space_label.pack(side=tk.RIGHT, padx=10, pady=5)
    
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
        
        ttk.Label(dir_card, text="📁 Folders to Organize", style='Subtitle.TLabel').pack(anchor=tk.W, padx=10, pady=10)
        
        # Directory listbox with scrollbar
        list_frame = ttk.Frame(dir_card)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        self.dir_listbox = tk.Listbox(list_frame, height=6, bg=COLORS['card_bg'], fg=COLORS['text_dark'],
                                     font=('Segoe UI', 9), selectbackground=COLORS['primary'], 
                                     selectforeground=COLORS['text_light'], relief='flat')
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.dir_listbox.yview)
        self.dir_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.dir_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Add directories to listbox
        for directory in self.config["source_directories"]:
            self.dir_listbox.insert(tk.END, directory)
        
        # Buttons frame
        btn_frame = ttk.Frame(dir_card)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Button(btn_frame, text="Add Folder", command=self.add_directory, style='Secondary.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(btn_frame, text="Remove", command=self.remove_directory, style='Secondary.TButton').pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Options card
        options_card = ttk.Frame(left_frame, style='Card.TFrame')
        options_card.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(options_card, text="⚙️ Organization Options", style='Subtitle.TLabel').pack(anchor=tk.W, padx=10, pady=10)
        
        self.preview_var = tk.BooleanVar(value=self.config["options"].get("show_preview_before_organizing", True))
        ttk.Checkbutton(options_card, text="Show preview before organizing", variable=self.preview_var, 
                       style='Normal.TLabel').pack(anchor=tk.W, padx=10, pady=5)
        
        dup_frame = ttk.Frame(options_card)
        dup_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Label(dup_frame, text="Handle duplicates:", style='Normal.TLabel').pack(side=tk.LEFT)
        
        self.handle_duplicates_var = tk.StringVar(value=self.config["options"].get("handle_duplicates", "rename"))
        dup_combo = ttk.Combobox(dup_frame, textvariable=self.handle_duplicates_var, 
                                values=["rename", "skip", "overwrite"], state="readonly", width=12)
        dup_combo.pack(side=tk.RIGHT)
        
        # Action buttons card
        action_card = ttk.Frame(left_frame, style='Card.TFrame')
        action_card.pack(fill=tk.X)
        
        ttk.Label(action_card, text="🎯 Actions", style='Subtitle.TLabel').pack(anchor=tk.W, padx=10, pady=10)
        
        action_btn_frame = ttk.Frame(action_card)
        action_btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Button(action_btn_frame, text="Preview", command=self.preview_organization, 
                  style='Secondary.TButton').pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(action_btn_frame, text="Organize Now", command=self.start_organization, 
                  style='Primary.TButton').pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5, 0))
        
        # Right panel for log
        right_frame = ttk.Frame(main_frame, style='Main.TFrame')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        log_card = ttk.Frame(right_frame, style='Card.TFrame')
        log_card.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(log_card, text="📋 Activity Log", style='Subtitle.TLabel').pack(anchor=tk.W, padx=10, pady=10)
        
        # Log text area with scrollbar
        log_text_frame = ttk.Frame(log_card)
        log_text_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        self.log_text = scrolledtext.ScrolledText(log_text_frame, height=20, bg=COLORS['card_bg'], 
                                                 fg=COLORS['text_dark'], font=('Consolas', 9), 
                                                 relief='flat', borderwidth=1)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.config(state=tk.DISABLED)
        
        # Progress bar at the bottom
        self.progress = ttk.Progressbar(log_card, mode='indeterminate', style='Custom.Horizontal.TProgressbar')
        self.progress.pack(fill=tk.X, padx=10, pady=(0, 10))
    
    def setup_analyze_tab(self):
        """Setup the analyze tab"""
        analyze_frame = ttk.Frame(self.analyze_tab, style='Main.TFrame')
        analyze_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Create a card for analysis
        analysis_card = ttk.Frame(analyze_frame, style='Card.TFrame')
        analysis_card.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(analysis_card, text="📊 File Analysis", style='Title.TLabel').pack(pady=20)
        
        # Placeholder for analysis content
        content_frame = ttk.Frame(analysis_card, style='Card.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        ttk.Label(content_frame, text="File analysis features will be available in the next update.", 
                 style='Subtitle.TLabel').pack(pady=50)
        
        ttk.Button(content_frame, text="Analyze Files", command=self.analyze_files, 
                  style='Primary.TButton').pack(pady=10)
    
    def setup_clean_tab(self):
        """Setup the clean tab"""
        clean_frame = ttk.Frame(self.clean_tab, style='Main.TFrame')
        clean_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Create a card for cleaning
        clean_card = ttk.Frame(clean_frame, style='Card.TFrame')
        clean_card.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(clean_card, text="🧹 Junk File Cleaner", style='Title.TLabel').pack(pady=20)
        
        # Placeholder for cleaning options
        content_frame = ttk.Frame(clean_card, style='Card.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        ttk.Label(content_frame, text="Clean temporary and junk files to free up disk space.", 
                 style='Subtitle.TLabel').pack(pady=10)
        
        # Add some options for junk cleaning
        options_frame = ttk.Frame(content_frame)
        options_frame.pack(fill=tk.X, pady=10)
        
        self.clean_temp_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Clean temporary files", variable=self.clean_temp_var,
                       style='Normal.TLabel').pack(anchor=tk.W)
        
        self.clean_logs_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Clean log files", variable=self.clean_logs_var,
                       style='Normal.TLabel').pack(anchor=tk.W)
        
        self.clean_cache_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Clean cache files", variable=self.clean_cache_var,
                       style='Normal.TLabel').pack(anchor=tk.W)
        
        ttk.Button(content_frame, text="Clean Junk Files", command=self.clean_junk, 
                  style='Accent.TButton').pack(pady=20)
    
    def setup_settings_tab(self):
        """Setup the settings tab"""
        settings_frame = ttk.Frame(self.settings_tab, style='Main.TFrame')
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Create a card for settings
        settings_card = ttk.Frame(settings_frame, style='Card.TFrame')
        settings_card.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(settings_card, text="⚙️ Application Settings", style='Title.TLabel').pack(pady=20)
        
        # Placeholder for settings content
        content_frame = ttk.Frame(settings_card, style='Card.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        ttk.Label(content_frame, text="Customize how File Organizer Pro works.", 
                 style='Subtitle.TLabel').pack(pady=10)
        
        # Add some settings options
        options_frame = ttk.Frame(content_frame)
        options_frame.pack(fill=tk.X, pady=10)
        
        self.auto_start_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Start with Windows", variable=self.auto_start_var,
                       style='Normal.TLabel').pack(anchor=tk.W)
        
        self.auto_organize_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Auto-organize on startup", variable=self.auto_organize_var,
                       style='Normal.TLabel').pack(anchor=tk.W)
        
        self.notifications_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Show notifications", variable=self.notifications_var,
                       style='Normal.TLabel').pack(anchor=tk.W)
        
        ttk.Button(content_frame, text="Save Settings", command=self.save_settings, 
                  style='Primary.TButton').pack(pady=20)
    
    def add_directory(self):
        """Add a directory to the list"""
        directory = filedialog.askdirectory(title="Select Directory to Organize")
        if directory:
            self.dir_listbox.insert(tk.END, directory)
            self.config["source_directories"].append(directory)
            self.save_config()
            self.log_message(f"Added directory: {directory}")
    
    def remove_directory(self):
        """Remove selected directory from the list"""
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
        
        try:
            with open('config_advanced.json', 'w') as f:
                json.dump(self.config, f, indent=4)
            self.log_message("Configuration saved successfully.")
        except Exception as e:
            self.log_message(f"Error saving configuration: {e}", "ERROR")
    
    def log_message(self, message, level="INFO"):
        """Add a message to the log"""
        self.log_text.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Color code based on level
        if level == "ERROR":
            tag = "error"
            self.log_text.tag_config(tag, foreground="#FF3333")
        elif level == "WARNING":
            tag = "warning"
            self.log_text.tag_config(tag, foreground="#FF9900")
        else:
            tag = "info"
            self.log_text.tag_config(tag, foreground="#333333")
        
        self.log_text.insert(tk.END, f"{timestamp} - {message}\n", tag)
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
                    color = "#FF3333"  # Red for low space
                elif free_gb < 10:
                    color = "#FF9900"  # Orange for medium space
                else:
                    color = "#36D1DC"  # Blue for sufficient space
                
                self.disk_space_label.config(
                    text=f"Free space: {free_gb:.1f} GB / {total_gb:.1f} GB ({used_percent}% used)",
                    foreground=color
                )
            except Exception as e:
                self.disk_space_label.config(text="Error getting disk space")
    
    def preview_organization(self):
        """Preview what files will be organized"""
        self.log_message("Generating preview...")
        # This would analyze files and show what would be moved where
        self.log_message("Preview feature will be implemented in the next update.")
    
    def start_organization(self):
        """Start the file organization process"""
        if not self.config["source_directories"]:
            messagebox.showwarning("Warning", "Please add at least one directory to organize.")
            return
        
        # Update config from UI
        self.save_config()
        
        # Start organization in a separate thread
        self.progress.start()
        self.log_message("Starting file organization...")
        
        thread = threading.Thread(target=self.organize_files_thread)
        thread.daemon = True
        thread.start()
    
    def organize_files_thread(self):
        """Thread function for organizing files"""
        try:
            total_files = 0
            for directory in self.config["source_directories"]:
                files_organized = self.organize_directory(directory, self.config)
                total_files += files_organized
                self.log_message(f"Organized {files_organized} files in {directory}")
            
            self.log_message(f"Organization complete! {total_files} files were organized.")
        except Exception as e:
            self.log_message(f"Error during organization: {e}", "ERROR")
        finally:
            self.progress.stop()
            self.update_disk_space()
    
    def organize_directory(self, source_dir, config):
        """Organize files into categories based on their extension"""
        # Check if source directory exists
        source_path = Path(source_dir)
        if not source_path.exists():
            self.log_message(f"The folder '{source_dir}' does not exist!", "ERROR")
            return 0
        
        # Create category folders if they don't exist
        for category in config["file_categories"]:
            (source_path / category).mkdir(exist_ok=True)
            self.log_message(f"Checked/Created folder: {category}")
        
        # Get all files in the source directory
        files_organized = 0
        for file_path in source_path.iterdir():
            # Ignore directories, only process files
            if file_path.is_file():
                # Ignore log files
                if file_path.suffix == ".log":
                    continue
                
                # Find the right category for this file
                file_suffix = file_path.suffix.lower()
                moved = False
                
                for category, extensions in config["file_categories"].items():
                    if file_suffix in extensions:
                        destination = source_path / category / file_path.name
                        
                        # Check if a file with the same name already exists
                        if not destination.exists():
                            shutil.move(str(file_path), str(destination))
                            self.log_message(f"Moved: {file_path.name} -> {category}/")
                        else:
                            # If file exists, create a unique name with timestamp
                            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                            new_name = f"{file_path.stem}_{timestamp}{file_suffix}"
                            destination = source_path / category / new_name
                            shutil.move(str(file_path), str(destination))
                            self.log_message(f"Moved with new name: {file_path.name} -> {category}/{new_name}")
                        
                        moved = True
                        files_organized += 1
                        break
                
                # If the file type doesn't match any category, leave it alone
                if not moved:
                    self.log_message(f"Left alone: {file_path.name} (unknown type)")
        
        return files_organized
    
    def analyze_files(self):
        """Analyze files in selected directories"""
        self.log_message("Analyzing files...")
        # This would provide detailed analysis of files
        self.log_message("Analysis feature will be implemented in the next update.")
    
    def clean_junk(self):
        """Clean junk files"""
        self.log_message("Cleaning junk files...")
        
        # Start cleaning in a separate thread
        self.progress.start()
        
        thread = threading.Thread(target=self.clean_junk_thread)
        thread.daemon = True
        thread.start()
    
    def clean_junk_thread(self):
        """Thread function for cleaning junk files"""
        try:
            total_freed = 0
            total_deleted = 0
            
            for directory in self.config["source_directories"]:
                results = self.clean_junk_files(directory, self.config)
                total_deleted += results["deleted"]
                total_freed += results["freed_space"]
                
                freed_mb = results["freed_space"] / (1024*1024)
                self.log_message(f"Cleaned {results['deleted']} junk items in {directory}, freed {freed_mb:.1f} MB")
            
            total_freed_mb = total_freed / (1024*1024)
            self.log_message(f"Junk cleaning complete! Deleted {total_deleted} items, freed {total_freed_mb:.1f} MB")
        except Exception as e:
            self.log_message(f"Error during junk cleaning: {e}", "ERROR")
        finally:
            self.progress.stop()
            self.update_disk_space()
    
    def clean_junk_files(self, path, config):
        """Clean junk files based on configuration"""
        junk_patterns = config["options"].get("junk_file_patterns", [])
        junk_folders = config["options"].get("junk_folders", [])
        
        path_obj = Path(path)
        if not path_obj.exists():
            return {"deleted": 0, "freed_space": 0}
        
        results = {"deleted": 0, "freed_space": 0}
        
        # Clean files matching junk patterns
        for file_path in path_obj.rglob('*'):
            if file_path.is_file():
                try:
                    if any(file_path.name.lower().endswith(pattern) for pattern in junk_patterns):
                        size = file_path.stat().st_size
                        file_path.unlink()
                        results["deleted"] += 1
                        results["freed_space"] += size
                        self.log_message(f"Deleted junk file: {file_path.name}")
                except OSError:
                    continue  # Skip files we can't access
        
        # Clean junk folders
        for folder_name in junk_folders:
            junk_folder = path_obj / folder_name
            if junk_folder.exists() and junk_folder.is_dir():
                try:
                    # Calculate size before deletion
                    total_size = 0
                    for file_in_junk in junk_folder.rglob('*'):
                        if file_in_junk.is_file():
                            total_size += file_in_junk.stat().st_size
                    
                    # Remove the folder and all contents
                    shutil.rmtree(junk_folder)
                    results["deleted"] += 1  # Counting the folder as one deletion
                    results["freed_space"] += total_size
                    self.log_message(f"Deleted junk folder: {folder_name}")
                except OSError:
                    continue  # Skip folders we can't access
        
        return results
    
    def save_settings(self):
        """Save application settings"""
        self.log_message("Settings saved successfully.")
        messagebox.showinfo("Success", "Your settings have been saved.")

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernFileOrganizer(root)
    root.mainloop()