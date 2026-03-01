"""
OfferShield AI - Utility Helpers and Common Functions
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List


def save_json_file(data: Dict[Any, Any], filepath: str) -> bool:
    """Save dictionary as JSON file"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving JSON: {e}")
        return False


def load_json_file(filepath: str) -> Dict:
    """Load JSON file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading JSON: {e}")
        return {}


def get_formatted_timestamp() -> str:
    """Get current timestamp in ISO format"""
    return datetime.now().isoformat()


def format_filesize(bytes_size: int) -> str:
    """Format bytes to human readable size"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} TB"


def safe_get_dict_value(data: Dict, *keys, default=None):
    """Safely get nested dictionary value"""
    current = data
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return default
    return current if current is not None else default


class Logger:
    """Simple logging utility"""
    
    @staticmethod
    def info(message: str):
        print(f"[INFO] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}")
    
    @staticmethod
    def warning(message: str):
        print(f"[WARNING] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}")
    
    @staticmethod
    def error(message: str):
        print(f"[ERROR] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {message}")
    
    @staticmethod
    def success(message: str):
        print(f"[SUCCESS] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - ✓ {message}")


if __name__ == '__main__':
    Logger.info("Utility module loaded")
    Logger.success("All utilities available")
