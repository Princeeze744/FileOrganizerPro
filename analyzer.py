# analyzer.py - File analysis functionality

import os
import math
from pathlib import Path
from collections import defaultdict

class FileAnalyzer:
    def __init__(self, config):
        self.config = config
    
    def analyze_directory(self, directory):
        """Analyze files in a directory"""
        dir_path = Path(directory)
        if not dir_path.exists():
            return {}
        
        analysis_data = {
            "total_files": 0,
            "total_size": 0,
            "by_category": {},
            "by_extension": defaultdict(int),
            "large_files": [],
            "recent_files": [],
            "old_files": []
        }
        
        categories = self.config.get("file_categories", {})
        
        # Initialize categories
        for category in categories:
            analysis_data["by_category"][category] = {"count": 0, "size": 0}
        
        # Add unknown category
        analysis_data["by_category"]["Unknown"] = {"count": 0, "size": 0}
        
        # Analyze all files
        for file_path in dir_path.rglob('*'):
            if file_path.is_file():
                try:
                    size = file_path.stat().st_size
                    ext = file_path.suffix.lower()
                    modified_time = file_path.stat().st_mtime
                    
                    analysis_data["total_files"] += 1
                    analysis_data["total_size"] += size
                    analysis_data["by_extension"][ext] += 1
                    
                    # Categorize the file
                    categorized = False
                    for category, extensions in categories.items():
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
                    
                    # Track recent files (modified in last 7 days)
                    from datetime import datetime, timedelta
                    week_ago = datetime.now() - timedelta(days=7)
                    if datetime.fromtimestamp(modified_time) > week_ago:
                        analysis_data["recent_files"].append({
                            "path": str(file_path),
                            "size": size,
                            "name": file_path.name,
                            "modified": modified_time
                        })
                    
                    # Track old files (not modified in last 90 days)
                    ninety_days_ago = datetime.now() - timedelta(days=90)
                    if datetime.fromtimestamp(modified_time) < ninety_days_ago:
                        analysis_data["old_files"].append({
                            "path": str(file_path),
                            "size": size,
                            "name": file_path.name,
                            "modified": modified_time
                        })
                        
                except (OSError, PermissionError):
                    continue  # Skip files we can't access
        
        return analysis_data
    
    def format_size(self, size_bytes):
        """Format size in bytes to human readable format"""
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        
        return f"{s} {size_names[i]}"