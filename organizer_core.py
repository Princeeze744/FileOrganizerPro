# organizer_core.py - Core organizing functions

import os
import shutil
import json
import logging
from pathlib import Path
from datetime import datetime
import psutil  # We'll install this later

def get_disk_space(path):
    """Get disk space information for the path"""
    try:
        usage = psutil.disk_usage(path)
        return {
            "total": usage.total,
            "used": usage.used,
            "free": usage.free,
            "percent": usage.percent
        }
    except Exception as e:
        logging.error(f"Error getting disk space: {e}")
        return None

def load_config(config_path="config_advanced.json"):
    """Load configuration from file"""
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logging.error(f"Configuration file {config_path} not found.")
        return None
    except json.JSONDecodeError as e:
        logging.error(f"Error parsing configuration file: {e}")
        return None

def analyze_directory(path, config):
    """Analyze directory and return file statistics"""
    file_stats = {
        "total_files": 0,
        "total_size": 0,
        "by_category": {category: {"count": 0, "size": 0} for category in config["file_categories"]},
        "unknown_types": {"count": 0, "size": 0},
        "duplicates": []
    }
    
    path_obj = Path(path)
    if not path_obj.exists():
        return file_stats
    
    # Get all files with their sizes
    all_files = []
    for file_path in path_obj.rglob('*'):
        if file_path.is_file():
            try:
                size = file_path.stat().st_size
                all_files.append({
                    "path": file_path,
                    "size": size,
                    "suffix": file_path.suffix.lower()
                })
                file_stats["total_files"] += 1
                file_stats["total_size"] += size
            except OSError:
                continue  # Skip files we can't access
    
    # Categorize files
    for file_info in all_files:
        categorized = False
        for category, extensions in config["file_categories"].items():
            if file_info["suffix"] in extensions:
                file_stats["by_category"][category]["count"] += 1
                file_stats["by_category"][category]["size"] += file_info["size"]
                categorized = True
                break
        
        if not categorized:
            file_stats["unknown_types"]["count"] += 1
            file_stats["unknown_types"]["size"] += file_info["size"]
    
    # Find potential duplicates (simplified approach)
    seen_sizes = {}
    for file_info in all_files:
        if file_info["size"] in seen_sizes:
            file_stats["duplicates"].append({
                "path": str(file_info["path"]),
                "size": file_info["size"],
                "match": seen_sizes[file_info["size"]]
            })
        else:
            seen_sizes[file_info["size"]] = str(file_info["path"])
    
    return file_stats

def clean_junk_files(path, config):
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
                    logging.info(f"Deleted junk file: {file_path.name}")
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
                logging.info(f"Deleted junk folder: {folder_name}")
            except OSError:
                continue  # Skip folders we can't access
    
    return results

def organize_directory(source_dir, config, logger):
    """Organize files into categories based on their extension"""
    # Check if source directory exists
    source_path = Path(source_dir)
    if not source_path.exists():
        logger.error(f"The folder '{source_dir}' does not exist!")
        return 0
    
    # Create category folders if they don't exist
    for category in config["file_categories"]:
        (source_path / category).mkdir(exist_ok=True)
        logger.info(f"Checked/Created folder: {category}")
    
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
                        logger.info(f"Moved: {file_path.name} -> {category}/")
                    else:
                        # If file exists, create a unique name with timestamp
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        new_name = f"{file_path.stem}_{timestamp}{file_suffix}"
                        destination = source_path / category / new_name
                        shutil.move(str(file_path), str(destination))
                        logger.info(f"Moved with new name: {file_path.name} -> {category}/{new_name}")
                    
                    moved = True
                    files_organized += 1
                    break
            
            # If the file type doesn't match any category, leave it alone
            if not moved:
                logger.info(f"Left alone: {file_path.name} (unknown type)")
    
    return files_organized