"""
Data validation module for customers and products.
"""
import re
from typing import Dict, List, Optional, Tuple


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class Validator:
    """Validates customer and product data."""
    
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    PHONE_REGEX = re.compile(r'^[\d\s\-\+\(\)]+$')
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format."""
        if not email or not isinstance(email, str):
            return False
        return bool(Validator.EMAIL_REGEX.match(email.strip()))
    
    @staticmethod
    def normalize_phone(phone: str) -> Optional[str]:
        """
        Normalize phone number by removing non-digit characters.
        
        Args:
            phone: Phone number string
            
        Returns:
            Normalized phone number or None if invalid
        """
        if not phone or not isinstance(phone, str):
            return None
        
        # Remove all non-digit characters
        normalized = re.sub(r'\D', '', phone.strip())
        
        # Basic validation - should have at least 7 digits
        if len(normalized) < 7:
            return None
        
        return normalized
    
    @staticmethod
    def validate_customer(customer: Dict) -> Tuple[bool, List[str]]:
        """
        Validate customer data.
        
        Args:
            customer: Customer dictionary with fields: name, email, phone, address, city, state, zip, country
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Required fields
        required_fields = ["name", "email", "phone", "address", "city", "state", "zip", "country"]
        for field in required_fields:
            if not customer.get(field):
                errors.append(f"Missing required field: {field}")
        
        # Validate email
        email = customer.get("email", "")
        if email and not Validator.validate_email(email):
            errors.append(f"Invalid email format: {email}")
        
        # Validate and normalize phone
        phone = customer.get("phone", "")
        if phone:
            normalized_phone = Validator.normalize_phone(phone)
            if not normalized_phone:
                errors.append(f"Invalid phone number: {phone}")
            else:
                # Update customer with normalized phone
                customer["phone"] = normalized_phone
        
        # Validate address components
        address = customer.get("address", "")
        if address and len(address.strip()) < 5:
            errors.append("Address is too short or invalid")
        
        # Validate zip/postal code
        zip_code = customer.get("zip", "")
        if zip_code and len(zip_code.strip()) < 3:
            errors.append("Zip/postal code is too short")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_product(product: Dict) -> Tuple[bool, List[str]]:
        """
        Validate product data.
        
        Args:
            product: Product dictionary with fields: variant_id (or product_name), quantity
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Must have either variant_id or product_name
        variant_id = product.get("variant_id")
        product_name = product.get("product_name")
        
        if not variant_id and not product_name:
            errors.append("Product must have either variant_id or product_name")
        
        # Validate variant_id if provided
        if variant_id:
            try:
                variant_id_int = int(variant_id)
                if variant_id_int <= 0:
                    errors.append("variant_id must be a positive integer")
            except (ValueError, TypeError):
                errors.append(f"Invalid variant_id: {variant_id}")
        
        # Validate quantity
        quantity = product.get("quantity", 1)
        try:
            quantity_int = int(quantity)
            if quantity_int <= 0:
                errors.append("Quantity must be a positive integer")
            elif quantity_int > 1000:  # Reasonable upper limit
                errors.append("Quantity exceeds maximum allowed (1000)")
        except (ValueError, TypeError):
            errors.append(f"Invalid quantity: {quantity}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_order_mapping(customer: Dict, products: List[Dict]) -> Tuple[bool, List[str]]:
        """
        Validate that an order mapping (customer + products) is valid.
        
        Args:
            customer: Customer dictionary
            products: List of product dictionaries
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Validate customer
        customer_valid, customer_errors = Validator.validate_customer(customer)
        if not customer_valid:
            errors.extend(customer_errors)
        
        # Validate products
        if not products or len(products) == 0:
            errors.append("Order must have at least one product")
        else:
            for i, product in enumerate(products):
                product_valid, product_errors = Validator.validate_product(product)
                if not product_valid:
                    errors.extend([f"Product {i+1}: {e}" for e in product_errors])
        
        return len(errors) == 0, errors
    
    @staticmethod
    def clean_address(address: str) -> str:
        """
        Clean and normalize address string.
        
        Args:
            address: Address string
            
        Returns:
            Cleaned address
        """
        if not address:
            return ""
        
        # Remove extra whitespace
        cleaned = " ".join(address.split())
        
        # Capitalize first letter of each word (optional)
        # cleaned = cleaned.title()
        
        return cleaned.strip()

