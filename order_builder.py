"""
Order builder module for constructing Shopify order payloads.
"""
from typing import Dict, List, Optional
from config import Config


class OrderBuilder:
    """Builds Shopify order payloads."""
    
    @staticmethod
    def build_shipping_address(customer: Dict) -> Dict:
        """
        Build shipping address from customer data.
        
        Args:
            customer: Customer dictionary with address fields
            
        Returns:
            Shopify shipping address dictionary
        """
        return {
            "first_name": customer.get("name", "").split()[0] if customer.get("name") else "",
            "last_name": " ".join(customer.get("name", "").split()[1:]) if customer.get("name") else "",
            "address1": customer.get("address", ""),
            "city": customer.get("city", ""),
            "province": customer.get("state", ""),
            "zip": customer.get("zip", ""),
            "country": customer.get("country", ""),
            "phone": customer.get("phone", "")
        }
    
    @staticmethod
    def build_line_items(products: List[Dict]) -> List[Dict]:
        """
        Build line items from product data.
        
        Args:
            products: List of product dictionaries with variant_id and quantity
            
        Returns:
            List of Shopify line item dictionaries
        """
        line_items = []
        
        for product in products:
            variant_id = product.get("variant_id")
            quantity = int(product.get("quantity", 1))
            
            if variant_id:
                line_item = {
                    "variant_id": int(variant_id),
                    "quantity": quantity
                }
                
                # Add properties if provided
                if "properties" in product:
                    line_item["properties"] = product["properties"]
                
                line_items.append(line_item)
        
        return line_items
    
    @staticmethod
    def build_order(
        customer: Dict,
        products: List[Dict],
        tags: Optional[List[str]] = None,
        note: Optional[str] = None,
        send_receipt: Optional[bool] = None
    ) -> Dict:
        """
        Build complete Shopify order payload.
        
        Args:
            customer: Customer dictionary
            products: List of product dictionaries
            tags: Optional list of tags to add to order
            note: Optional note for the order
            send_receipt: Whether to send order confirmation email (defaults to config)
            
        Returns:
            Complete Shopify order payload dictionary
        """
        # Default tags
        order_tags = list(Config.DEFAULT_ORDER_TAGS) if Config.DEFAULT_ORDER_TAGS else []
        if tags:
            order_tags.extend(tags)
        
        # Build order payload
        order = {
            "email": customer.get("email", ""),
            "financial_status": "pending",  # COD
            "send_receipt": send_receipt if send_receipt is not None else Config.SEND_ORDER_CONFIRMATION_EMAIL,
            "send_fulfillment_receipt": False,
            "shipping_address": OrderBuilder.build_shipping_address(customer),
            "billing_address": OrderBuilder.build_shipping_address(customer),  # Same as shipping for COD
            "line_items": OrderBuilder.build_line_items(products),
            "tags": ",".join(order_tags) if order_tags else ""
        }
        
        # Add note if provided
        if note:
            order["note"] = note
        
        # Add customer phone if available
        if customer.get("phone"):
            if not order.get("note"):
                order["note"] = ""
            order["note"] += f"\nPhone: {customer.get('phone')}"
        
        return order
    
    @staticmethod
    def add_custom_attributes(order: Dict, attributes: Dict) -> Dict:
        """
        Add custom attributes to order.
        
        Args:
            order: Order dictionary
            attributes: Dictionary of custom attributes
            
        Returns:
            Order dictionary with custom attributes added
        """
        if "note_attributes" not in order:
            order["note_attributes"] = []
        
        for key, value in attributes.items():
            order["note_attributes"].append({
                "name": str(key),
                "value": str(value)
            })
        
        return order

