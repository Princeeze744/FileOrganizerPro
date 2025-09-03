# config.py - Configuration management

import json
from pathlib import Path
from pathlib import Path

class ConfigManager:
    def __init__(self, config_path="config_pro.json"):
        self.config_path = config_path
        self.config = self.load_config()
    
    def load_config(self):
        """Load configuration from file or create default"""
        try:
            with open(self.config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Create default config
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
            
            self.save_config(default_config)
            return default_config
        except json.JSONDecodeError as e:
            print(f"Error parsing configuration file: {e}")
            return None
    
    def save_config(self, config=None):
        """Save configuration to file"""
        if config is None:
            config = self.config
            
        try:
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving configuration: {e}")
            return False
    
    def get(self, key, default=None):
        """Get a configuration value"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key, value):
        """Set a configuration value"""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        return self.save_config()