"""
Logging module for tracking order creation results.
"""
import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path
from config import Config


class Logger:
    """Structured logger for order creation operations."""
    
    def __init__(self, log_file: Optional[str] = None):
        """
        Initialize logger.
        
        Args:
            log_file: Optional custom log file path
        """
        self.log_file = log_file or Config.LOG_FILE
        self.log_dir = Config.LOG_DIR
        self.logs: List[Dict] = []
        
        # Create log directory if it doesn't exist
        if self.log_dir:
            Path(self.log_dir).mkdir(parents=True, exist_ok=True)
            self.log_file = os.path.join(self.log_dir, os.path.basename(self.log_file))
    
    def log_order_attempt(
        self,
        customer: Dict,
        products: List[Dict],
        success: bool,
        order_id: Optional[str] = None,
        error: Optional[str] = None,
        api_response: Optional[Dict] = None
    ):
        """
        Log an order creation attempt.
        
        Args:
            customer: Customer dictionary
            products: List of product dictionaries
            success: Whether order creation was successful
            order_id: Shopify order ID if successful
            error: Error message if failed
            api_response: Full API response if available
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "success": success,
            "customer": {
                "name": customer.get("name", ""),
                "email": customer.get("email", "")
            },
            "products": [
                {
                    "variant_id": p.get("variant_id"),
                    "quantity": p.get("quantity", 1)
                }
                for p in products
            ],
            "order_id": order_id,
            "error": error,
            "api_response": api_response
        }
        
        self.logs.append(log_entry)
        self._write_log_entry(log_entry)
    
    def _write_log_entry(self, log_entry: Dict):
        """
        Write a single log entry to file (append mode).
        
        Args:
            log_entry: Log entry dictionary
        """
        try:
            # Read existing logs if file exists
            existing_logs = []
            if os.path.exists(self.log_file):
                try:
                    with open(self.log_file, 'r', encoding='utf-8') as f:
                        content = f.read().strip()
                        if content:
                            existing_logs = json.loads(content)
                            if not isinstance(existing_logs, list):
                                existing_logs = [existing_logs]
                except (json.JSONDecodeError, IOError):
                    existing_logs = []
            
            # Append new log entry
            existing_logs.append(log_entry)
            
            # Write back to file
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(existing_logs, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            # Fallback: print to console if file write fails
            print(f"Warning: Failed to write log entry: {str(e)}")
            print(f"Log entry: {json.dumps(log_entry, indent=2)}")
    
    def get_summary(self) -> Dict:
        """
        Get summary statistics from logs.
        
        Returns:
            Dictionary with summary statistics
        """
        total = len(self.logs)
        successful = sum(1 for log in self.logs if log.get("success", False))
        failed = total - successful
        
        errors = [
            {
                "timestamp": log.get("timestamp"),
                "customer": log.get("customer", {}).get("email", "Unknown"),
                "error": log.get("error", "Unknown error")
            }
            for log in self.logs if not log.get("success", False)
        ]
        
        return {
            "total_orders": total,
            "successful": successful,
            "failed": failed,
            "success_rate": (successful / total * 100) if total > 0 else 0,
            "errors": errors
        }
    
    def export_summary(self, output_file: Optional[str] = None):
        """
        Export summary to a JSON file.
        
        Args:
            output_file: Optional output file path
        """
        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = os.path.join(
                self.log_dir if self.log_dir else ".",
                f"order_summary_{timestamp}.json"
            )
        
        summary = self.get_summary()
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, indent=2, ensure_ascii=False)
            print(f"Summary exported to: {output_file}")
        except Exception as e:
            print(f"Error exporting summary: {str(e)}")
    
    def get_all_logs(self) -> List[Dict]:
        """
        Get all logged entries.
        
        Returns:
            List of all log entries
        """
        return self.logs.copy()

