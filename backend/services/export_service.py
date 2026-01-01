"""
Export Service
Handles exporting data to different formats (JSON, CSV, Excel)
"""
import json
import csv
import os
from typing import List
from datetime import datetime
import pandas as pd
from config import settings


def ensure_export_directory():
    """Create export directory if it doesn't exist"""
    os.makedirs(settings.EXPORT_PATH, exist_ok=True)


def export_to_json(user_id: int, data: List) -> str:
    """Export data to JSON file"""
    ensure_export_directory()
    
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"data_export_{user_id}_{timestamp}.json"
    file_path = os.path.join(settings.EXPORT_PATH, filename)
    
    # Convert SQLAlchemy objects to dicts
    export_data = []
    for item in data:
        export_data.append({
            "id": item.id,
            "category": item.data_category,
            "data": item.normalized_content,
            "created_at": item.created_at.isoformat()
        })
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)
    
    return file_path


def export_to_csv(user_id: int, data: List) -> str:
    """Export data to CSV file"""
    ensure_export_directory()
    
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"data_export_{user_id}_{timestamp}.csv"
    file_path = os.path.join(settings.EXPORT_PATH, filename)
    
    # Flatten data for CSV
    rows = []
    for item in data:
        content = item.normalized_content
        row = {
            "id": item.id,
            "category": item.data_category,
            "platform": content.get("platform", ""),
            "created_at": item.created_at.isoformat(),
            "content": json.dumps(content)  # Store complex data as JSON string
        }
        rows.append(row)
    
    if rows:
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    
    return file_path


def export_to_excel(user_id: int, data: List) -> str:
    """Export data to Excel file with multiple sheets"""
    ensure_export_directory()
    
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"data_export_{user_id}_{timestamp}.xlsx"
    file_path = os.path.join(settings.EXPORT_PATH, filename)
    
    # Group data by category
    categories = {}
    for item in data:
        category = item.data_category
        if category not in categories:
            categories[category] = []
        
        categories[category].append({
            "id": item.id,
            "platform": item.normalized_content.get("platform", ""),
            "created_at": item.created_at.isoformat(),
            "data": json.dumps(item.normalized_content)
        })
    
    # Create Excel file with multiple sheets
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        for category, items in categories.items():
            if items:
                df = pd.DataFrame(items)
                sheet_name = category[:31]  # Excel sheet name limit
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        # Add summary sheet
        summary_data = {
            "Category": list(categories.keys()),
            "Count": [len(items) for items in categories.values()]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
    
    return file_path


def get_export_file_size(file_path: str) -> int:
    """Get file size in bytes"""
    if os.path.exists(file_path):
        return os.path.getsize(file_path)
    return 0
