# organizer.py - File organization logic

import os
import shutil
from pathlib import Path
from datetime import datetime
import logging

class FileOrganizer:
    def __init__(self, config):
        self.config = config
    
    def organize_directory(self, directory, callback=None):
        """Organize files in a directory"""
        source_path = Path(directory)
        if not source_path.exists():
            if callback:
                callback(f"The folder '{directory}' does not exist!", "ERROR")
            return 0
        
        # Create category folders
        categories = self.config.get("file_categories", {})
        for category in categories:
            (source_path / category).mkdir(exist_ok=True)
            if callback:
                callback(f"Checked/Created folder: {category}")
        
        # Get all files in the source directory
        files_organized = 0
        files_skipped = 0
        
        for file_path in source_path.iterdir():
            # Only process files
            if file_path.is_file():
                # Skip log files
                if file_path.suffix == ".log":
                    continue
                
                # Check if file is already organized
                if self.is_file_organized(file_path, categories):
                    files_skipped += 1
                    if callback:
                        callback(f"Skipped: {file_path.name} (already organized)")
                    continue
                
                # Find the right category for this file
                file_suffix = file_path.suffix.lower()
                moved = False
                
                for category, extensions in categories.items():
                    if file_suffix in extensions:
                        destination = source_path / category / file_path.name
                        
                        # Handle duplicates based on config
                        duplicate_handling = self.config.get("options.handle_duplicates", "rename")
                        if destination.exists():
                            if duplicate_handling == "rename":
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                new_name = f"{file_path.stem}_{timestamp}{file_suffix}"
                                destination = source_path / category / new_name
                                shutil.move(str(file_path), str(destination))
                                if callback:
                                    callback(f"Moved with new name: {file_path.name} -> {category}/{new_name}")
                            elif duplicate_handling == "skip":
                                if callback:
                                    callback(f"Skipped: {file_path.name} (duplicate in {category})")
                                continue
                            else:  # overwrite
                                destination.unlink()  # Remove existing file
                                shutil.move(str(file_path), str(destination))
                                if callback:
                                    callback(f"Overwritten: {file_path.name} -> {category}/")
                        else:
                            shutil.move(str(file_path), str(destination))
                            if callback:
                                callback(f"Moved: {file_path.name} -> {category}/")
                        
                        moved = True
                        files_organized += 1
                        break
                
                # If the file type doesn't match any category, leave it alone
                if not moved:
                    if callback:
                        callback(f"Left alone: {file_path.name} (unknown type)")
        
        return files_organized, files_skipped
    
    def is_file_organized(self, file_path, categories):
        """Check if a file is already in the correct category folder"""
        # If file is already in a category folder, it's organized
        parent_name = file_path.parent.name
        file_suffix = file_path.suffix.lower()
        
        # Check if parent folder is a category that matches this file type
        if parent_name in categories:
            if file_suffix in categories[parent_name]:
                return True
        
        return False
    
    def preview_organization(self, directory, callback=None):
        """Preview what files would be organized"""
        source_path = Path(directory)
        if not source_path.exists():
            if callback:
                callback(f"The folder '{directory}' does not exist!", "ERROR")
            return {}
        
        categories = self.config.get("file_categories", {})
        preview_data = {
            "total_files": 0,
            "to_organize": 0,
            "to_skip": 0,
            "unknown_types": 0,
            "by_category": {category: 0 for category in categories}
        }
        
        for file_path in source_path.iterdir():
            if file_path.is_file() and file_path.suffix != ".log":
                preview_data["total_files"] += 1
                
                # Check if file is already organized
                if self.is_file_organized(file_path, categories):
                    preview_data["to_skip"] += 1
                    continue
                
                # Check if file matches any category
                file_suffix = file_path.suffix.lower()
                categorized = False
                
                for category, extensions in categories.items():
                    if file_suffix in extensions:
                        preview_data["to_organize"] += 1
                        preview_data["by_category"][category] += 1
                        categorized = True
                        break
                
                if not categorized:
                    preview_data["unknown_types"] += 1
        
        return preview_data