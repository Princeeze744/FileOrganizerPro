# professional_organizer.py - Professional File Organizer with Advanced GUI

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
import json
from pathlib import Path
from datetime import datetime
import psutil
from organizer_core import load_config, organize_directory, analyze_directory, clean_junk_files, get_disk_space

class ProfessionalFileOrganizer:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional File Organizer")
        self.root.geometry("1000x700")
        self.root.minsize(900, 600)
        
        # Load configuration
        self.config = load_config("config_advanced.json")
        if not self.config:
            messagebox.showerror("Error", "Failed to load configuration. Using default settings.")
            self.config = {
                "source_directories": [str(Path.home() / "Downloads")],
                "file_categories": {},
                "options": {}
            }
        
        # Setup style
        self.setup_style()
        
        # Create GUI
        self.create_gui()
        
        # Initial update
        self.update_disk_space()
        
    def setup_style(self):
        """Setup modern styling"""
        style = ttk.Style()
        style.theme_use('clam')  # Modern theme
        
        # Configure colors
        style.configure('TFrame', background='#f0f0f0')
        style.configure('TLabel', background='#f0f0f0', font=('Segoe UI', 10))
        style.configure('Title.TLabel', background='#f0f0f0', font=('Segoe UI', 16, 'bold'))
        style.configure('TButton', font=('Segoe UI', 10))
        style.configure('Action.TButton', font=('Segoe UI', 10, 'bold'))
        style.configure('TNotebook', background='#f0f0f0')
        style.configure('TNotebook.Tab', font=('Segoe UI', 10))
        
    def create_gui(self):
        """Create the main GUI"""
        # Create main notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs
        self.organize_tab = ttk.Frame(self.notebook)
        self.analyze_tab = ttk.Frame(self.notebook)
        self.clean_tab = ttk.Frame(self.notebook)
        self.settings_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.organize_tab, text="Organize")
        self.notebook.add(self.analyze_tab, text="Analyze")
        self.notebook.add(self.clean_tab, text="Clean Junk")
        self.notebook.add(self.settings_tab, text="Settings")
        
        # Setup each tab
        self.setup_organize_tab()
        self.setup_analyze_tab()
        self.setup_clean_tab()
        self.setup_settings_tab()
        
        # Status bar
        self.status_frame = ttk.Frame(self.root)
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = ttk.Label(self.status_frame, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(fill=tk.X, padx=5, pady=2)
        
        # Disk space indicator
        self.disk_space_label = ttk.Label(self.status_frame, text="", relief=tk.SUNKEN, anchor=tk.E)
        self.disk_space_label.pack(fill=tk.X, padx=5, pady=2)
    
    def setup_organize_tab(self):
        """Setup the organize tab"""
        # Main frame
        main_frame = ttk.Frame(self.organize_tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = ttk.Label(main_frame, text="File Organizer", style="Title.TLabel")
        title_label.pack(pady=(0, 20))
        
        # Directories frame
        dir_frame = ttk.LabelFrame(main_frame, text="Directories to Organize", padding=10)
        dir_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.dir_listbox = tk.Listbox(dir_frame, height=4)
        self.dir_listbox.pack(fill=tk.X, pady=(0, 5))
        
        # Add directories to listbox
        for directory in self.config["source_directories"]:
            self.dir_listbox.insert(tk.END, directory)
        
        # Buttons frame
        btn_frame = ttk.Frame(dir_frame)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="Add Directory", command=self.add_directory).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="Remove Directory", command=self.remove_directory).pack(side=tk.LEFT)
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Options", padding=10)
        options_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.preview_var = tk.BooleanVar(value=self.config["options"].get("show_preview_before_organizing", True))
        ttk.Checkbutton(options_frame, text="Show preview before organizing", variable=self.preview_var).pack(anchor=tk.W)
        
        self.handle_duplicates_var = tk.StringVar(value=self.config["options"].get("handle_duplicates", "rename"))
        dup_frame = ttk.Frame(options_frame)
        dup_frame.pack(fill=tk.X, pady=(5, 0))
        ttk.Label(dup_frame, text="Handle duplicates:").pack(side=tk.LEFT)
        ttk.Combobox(dup_frame, textvariable=self.handle_duplicates_var, 
                    values=["rename", "skip", "overwrite"], state="readonly", width=10).pack(side=tk.LEFT, padx=(5, 0))
        
        # Action buttons
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(action_frame, text="Preview", command=self.preview_organization, style="Action.TButton").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(action_frame, text="Organize Now", command=self.start_organization, style="Action.TButton").pack(side=tk.LEFT)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.pack(fill=tk.X, pady=(20, 0))
        
        # Log area
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.config(state=tk.DISABLED)
    
    def setup_analyze_tab(self):
        """Setup the analyze tab"""
        # This tab would show detailed analysis of files
        analyze_frame = ttk.Frame(self.analyze_tab)
        analyze_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(analyze_frame, text="File Analysis", style="Title.TLabel").pack(pady=(0, 20))
        
        # Placeholder for analysis content
        ttk.Label(analyze_frame, text="File analysis features will be implemented here").pack()
        
        ttk.Button(analyze_frame, text="Analyze Now", command=self.analyze_files).pack(pady=20)
    
    def setup_clean_tab(self):
        """Setup the clean tab"""
        clean_frame = ttk.Frame(self.clean_tab)
        clean_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(clean_frame, text="Junk File Cleaner", style="Title.TLabel").pack(pady=(0, 20))
        
        # Placeholder for cleaning options
        ttk.Label(clean_frame, text="Clean temporary and junk files to free up space").pack()
        
        ttk.Button(clean_frame, text="Clean Junk Files", command=self.clean_junk).pack(pady=20)
    
    def setup_settings_tab(self):
        """Setup the settings tab"""
        settings_frame = ttk.Frame(self.settings_tab)
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        ttk.Label(settings_frame, text="Settings", style="Title.TLabel").pack(pady=(0, 20))
        
        # Placeholder for settings
        ttk.Label(settings_frame, text="Application settings will be implemented here").pack()
    
    def add_directory(self):
        """Add a directory to the list"""
        directory = filedialog.askdirectory(title="Select Directory to Organize")
        if directory:
            self.dir_listbox.insert(tk.END, directory)
            self.config["source_directories"].append(directory)
            self.save_config()
    
    def remove_directory(self):
        """Remove selected directory from the list"""
        selection = self.dir_listbox.curselection()
        if selection:
            index = selection[0]
            self.dir_listbox.delete(index)
            del self.config["source_directories"][index]
            self.save_config()
    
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
        self.log_text.insert(tk.END, f"{timestamp} - {level} - {message}\n")
        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)
        
        # Update status bar
        self.status_label.config(text=message)
    
    def update_disk_space(self):
        """Update disk space information"""
        if self.config["source_directories"]:
            disk_info = get_disk_space(self.config["source_directories"][0])
            if disk_info:
                total_gb = disk_info["total"] / (1024**3)
                free_gb = disk_info["free"] / (1024**3)
                self.disk_space_label.config(text=f"Total: {total_gb:.1f} GB | Free: {free_gb:.1f} GB | Used: {disk_info['percent']}%")
    
    def preview_organization(self):
        """Preview what files will be organized"""
        self.log_message("Generating preview...")
        # This would analyze files and show what would be moved where
        self.log_message("Preview feature will be implemented in future version.")
    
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
                files_organized = organize_directory(directory, self.config, self)
                total_files += files_organized
                self.log_message(f"Organized {files_organized} files in {directory}")
            
            self.log_message(f"Organization complete! {total_files} files were organized.")
        except Exception as e:
            self.log_message(f"Error during organization: {e}", "ERROR")
        finally:
            self.progress.stop()
            self.update_disk_space()
    
    def analyze_files(self):
        """Analyze files in selected directories"""
        self.log_message("Analyzing files...")
        # This would provide detailed analysis of files
        self.log_message("Analysis feature will be implemented in future version.")
    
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
                results = clean_junk_files(directory, self.config)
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

if __name__ == "__main__":
    root = tk.Tk()
    app = ProfessionalFileOrganizer(root)
    root.mainloop()