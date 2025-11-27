"""
Data loader module for reading customer and product data from various sources.
"""
import json
import csv
import os
from typing import Dict, List, Optional
from pathlib import Path


class DataLoadError(Exception):
    """Custom exception for data loading errors."""
    pass


class DataLoader:
    """Loads customer and product data from various sources."""
    
    @staticmethod
    def load_json(file_path: str) -> Dict:
        """
        Load data from a JSON file.
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            Parsed JSON data
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            raise DataLoadError(f"File not found: {file_path}")
        except json.JSONDecodeError as e:
            raise DataLoadError(f"Invalid JSON in {file_path}: {str(e)}")
    
    @staticmethod
    def load_csv(file_path: str) -> List[Dict]:
        """
        Load data from a CSV file.
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            List of dictionaries, one per row
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                return list(reader)
        except FileNotFoundError:
            raise DataLoadError(f"File not found: {file_path}")
        except Exception as e:
            raise DataLoadError(f"Error reading CSV {file_path}: {str(e)}")
    
    @staticmethod
    def load_customers_from_json(file_path: str) -> List[Dict]:
        """
        Load customer data from JSON file.
        
        Expected format:
        {
            "customers": [
                {
                    "name": "...",
                    "email": "...",
                    "phone": "...",
                    "address": "...",
                    "city": "...",
                    "state": "...",
                    "zip": "...",
                    "country": "..."
                }
            ]
        }
        
        OR
        
        [
            {
                "name": "...",
                ...
            }
        ]
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            List of customer dictionaries
        """
        data = DataLoader.load_json(file_path)
        
        # Handle both formats
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and "customers" in data:
            return data["customers"]
        else:
            raise DataLoadError(f"Invalid JSON format in {file_path}. Expected list or object with 'customers' key.")
    
    @staticmethod
    def load_customers_from_csv(file_path: str) -> List[Dict]:
        """
        Load customer data from CSV file.
        
        Expected columns: name, email, phone, address, city, state, zip, country
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            List of customer dictionaries
        """
        rows = DataLoader.load_csv(file_path)
        
        # Normalize column names (case-insensitive, strip whitespace)
        normalized_rows = []
        for row in rows:
            normalized = {}
            for key, value in row.items():
                normalized[key.strip().lower()] = value.strip() if value else ""
            normalized_rows.append(normalized)
        
        return normalized_rows
    
    @staticmethod
    def load_products_from_json(file_path: str) -> List[Dict]:
        """
        Load product data from JSON file.
        
        Expected format:
        {
            "products": [
                {
                    "variant_id": 123,
                    "quantity": 1
                }
            ]
        }
        
        OR
        
        [
            {
                "variant_id": 123,
                "quantity": 1
            }
        ]
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            List of product dictionaries
        """
        data = DataLoader.load_json(file_path)
        
        # Handle both formats
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and "products" in data:
            return data["products"]
        else:
            raise DataLoadError(f"Invalid JSON format in {file_path}. Expected list or object with 'products' key.")
    
    @staticmethod
    def load_products_from_csv(file_path: str) -> List[Dict]:
        """
        Load product data from CSV file.
        
        Expected columns: variant_id (or product_name), quantity
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            List of product dictionaries
        """
        rows = DataLoader.load_csv(file_path)
        
        # Normalize column names
        normalized_rows = []
        for row in rows:
            normalized = {}
            for key, value in row.items():
                normalized[key.strip().lower()] = value.strip() if value else ""
            normalized_rows.append(normalized)
        
        return normalized_rows
    
    @staticmethod
    def load_order_mappings_from_json(file_path: str) -> List[Dict]:
        """
        Load order mappings from JSON file.
        
        Expected format:
        {
            "orders": [
                {
                    "customer": {...},
                    "products": [...]
                }
            ]
        }
        
        OR
        
        [
            {
                "customer": {...},
                "products": [...]
            }
        ]
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            List of order mapping dictionaries
        """
        data = DataLoader.load_json(file_path)
        
        # Handle both formats
        if isinstance(data, list):
            return data
        elif isinstance(data, dict) and "orders" in data:
            return data["orders"]
        else:
            raise DataLoadError(f"Invalid JSON format in {file_path}. Expected list or object with 'orders' key.")
    
    @staticmethod
    def load_from_file(file_path: str) -> Dict:
        """
        Auto-detect file type and load data.
        
        Args:
            file_path: Path to data file
            
        Returns:
            Loaded data (format depends on file type)
        """
        path = Path(file_path)
        
        if not path.exists():
            raise DataLoadError(f"File not found: {file_path}")
        
        extension = path.suffix.lower()
        
        if extension == ".json":
            return DataLoader.load_json(file_path)
        elif extension == ".csv":
            return DataLoader.load_csv(file_path)
        else:
            raise DataLoadError(f"Unsupported file type: {extension}. Supported: .json, .csv")

