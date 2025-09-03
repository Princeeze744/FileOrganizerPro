# cleaner.py - Junk file cleaning functionality

import os
import shutil
from pathlib import Path

class JunkCleaner:
    def __init__(self, config):
        self.config = config
    
    def scan_junk_files(self, directory):
        """Scan for junk files in a directory"""
        dir_path = Path(directory)
        if not dir_path.exists():
            return 0, 0
        
        junk_patterns = self.config.get("options.junk_file_patterns", [])
        junk_folders = self.config.get("options.junk_folders", [])
        min_file_size = self.config.get("options.min_file_size_mb", 0.1) * 1024 * 1024
        
        junk_count = 0
        junk_size = 0
        
        # Scan files matching junk patterns
        for file_path in dir_path.rglob('*'):
            if file_path.is_file():
                try:
                    size = file_path.stat().st_size
                    
                    # Skip files that are too small
                    if size < min_file_size:
                        continue
                    
                    # Check if file matches junk patterns
                    if any(file_path.name.lower().endswith(pattern) for pattern in junk_patterns):
                        junk_count += 1
                        junk_size += size
                        continue
                    
                    # Check if file is in a junk folder
                    for folder in junk_folders:
                        if folder.lower() in str(file_path).lower():
                            junk_count += 1
                            junk_size += size
                            break
                            
                except (OSError, PermissionError):
                    continue  # Skip files we can't access
        
        return junk_count, junk_size
    
    def clean_junk_files(self, directory, callback=None):
        """Clean junk files in a directory"""
        dir_path = Path(directory)
        if not dir_path.exists():
            if callback:
                callback(f"The folder '{directory}' does not exist!", "ERROR")
            return 0, 0
        
        junk_patterns = self.config.get("options.junk_file_patterns", [])
        junk_folders = self.config.get("options.junk_folders", [])
        min_file_size = self.config.get("options.min_file_size_mb", 0.1) * 1024 * 1024
        
        deleted_count = 0
        freed_space = 0
        
        # Clean files matching junk patterns
        for file_path in dir_path.rglob('*'):
            if file_path.is_file():
                try:
                    size = file_path.stat().st_size
                    
                    # Skip files that are too small
                    if size < min_file_size:
                        continue
                    
                    # Check if file matches junk patterns
                    if any(file_path.name.lower().endswith(pattern) for pattern in junk_patterns):
                        file_path.unlink()
                        deleted_count += 1
                        freed_space += size
                        if callback:
                            callback(f"Deleted junk file: {file_path.name}")
                        continue
                    
                    # Check if file is in a junk folder
                    for folder in junk_folders:
                        if folder.lower() in str(file_path).lower():
                            file_path.unlink()
                            deleted_count += 1
                            freed_space += size
                            if callback:
                                callback(f"Deleted junk file: {file_path.name}")
                            break
                            
                except (OSError, PermissionError):
                    continue  # Skip files we can't access
        
        # Clean empty junk folders
        for folder in junk_folders:
            junk_folder = dir_path / folder
            if junk_folder.exists() and junk_folder.is_dir():
                try:
                    # Check if folder is empty
                    if not any(junk_folder.iterdir()):
                        junk_folder.rmdir()
                        if callback:
                            callback(f"Deleted empty folder: {folder}")
                except (OSError, PermissionError):
                    continue  # Skip folders we can't access
        
        return deleted_count, freed_space