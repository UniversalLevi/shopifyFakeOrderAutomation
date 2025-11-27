"""
Main orchestrator for Shopify order creation automation.
"""
import time
from typing import Dict, List, Optional
from shopify_client import ShopifyClient, ShopifyAPIError
from validator import Validator, ValidationError
from order_builder import OrderBuilder
from logger import Logger
from config import Config


class OrderCreator:
    """Main class for orchestrating order creation."""
    
    def __init__(self):
        """Initialize the order creator."""
        self.shopify_client = ShopifyClient()
        self.logger = Logger()
        self.variant_cache: Dict[str, int] = {}  # Cache for product_name -> variant_id mapping
    
    def find_variant_id_by_name(self, product_name: str, quantity: int = 1) -> Optional[int]:
        """
        Find variant ID by product name.
        
        Args:
            product_name: Product name to search for
            quantity: Quantity needed (used for variant selection if multiple variants)
            
        Returns:
            Variant ID or None if not found
        """
        # Check cache first
        if product_name in self.variant_cache:
            return self.variant_cache[product_name]
        
        # Search for products
        products = self.shopify_client.search_products(product_name, limit=10)
        
        if not products:
            return None
        
        # Use first product's first variant (or best match)
        # In production, you might want more sophisticated matching
        for product in products:
            if product.get("title", "").lower() == product_name.lower():
                variants = product.get("variants", [])
                if variants:
                    variant_id = variants[0].get("id")
                    self.variant_cache[product_name] = variant_id
                    return variant_id
        
        # Fallback: use first product's first variant
        if products:
            variants = products[0].get("variants", [])
            if variants:
                variant_id = variants[0].get("id")
                self.variant_cache[product_name] = variant_id
                return variant_id
        
        return None
    
    def prepare_products(self, products: List[Dict]) -> List[Dict]:
        """
        Prepare products by resolving variant IDs if needed.
        
        Args:
            products: List of product dictionaries
            
        Returns:
            List of products with resolved variant IDs
        """
        prepared_products = []
        
        for product in products:
            variant_id = product.get("variant_id")
            product_name = product.get("product_name")
            
            # If variant_id is provided, use it
            if variant_id:
                try:
                    variant_id_int = int(variant_id)
                    # Verify variant exists
                    variant_data = self.shopify_client.get_product_variant(variant_id_int)
                    if variant_data:
                        prepared_products.append({
                            "variant_id": variant_id_int,
                            "quantity": int(product.get("quantity", 1))
                        })
                    else:
                        self.logger.log_order_attempt(
                            customer={},
                            products=[product],
                            success=False,
                            error=f"Variant ID {variant_id} not found in Shopify"
                        )
                except (ValueError, TypeError):
                    self.logger.log_order_attempt(
                        customer={},
                        products=[product],
                        success=False,
                        error=f"Invalid variant_id: {variant_id}"
                    )
            
            # If product_name is provided, search for variant
            elif product_name:
                variant_id = self.find_variant_id_by_name(product_name)
                if variant_id:
                    prepared_products.append({
                        "variant_id": variant_id,
                        "quantity": int(product.get("quantity", 1))
                    })
                else:
                    self.logger.log_order_attempt(
                        customer={},
                        products=[product],
                        success=False,
                        error=f"Product '{product_name}' not found in Shopify"
                    )
            else:
                self.logger.log_order_attempt(
                    customer={},
                    products=[product],
                    success=False,
                    error="Product must have either variant_id or product_name"
                )
        
        return prepared_products
    
    def create_order(
        self,
        customer: Dict,
        products: List[Dict],
        tags: Optional[List[str]] = None,
        note: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Create a single order for a customer.
        
        Args:
            customer: Customer dictionary
            products: List of product dictionaries
            tags: Optional list of tags
            note: Optional order note
            
        Returns:
            Created order data or None if failed
        """
        # Validate order mapping
        is_valid, errors = Validator.validate_order_mapping(customer, products)
        if not is_valid:
            error_msg = "; ".join(errors)
            self.logger.log_order_attempt(
                customer=customer,
                products=products,
                success=False,
                error=f"Validation failed: {error_msg}"
            )
            return None
        
        # Prepare products (resolve variant IDs)
        prepared_products = self.prepare_products(products)
        if not prepared_products:
            self.logger.log_order_attempt(
                customer=customer,
                products=products,
                success=False,
                error="No valid products found after preparation"
            )
            return None
        
        # Build order payload
        order_payload = OrderBuilder.build_order(
            customer=customer,
            products=prepared_products,
            tags=tags,
            note=note
        )
        
        # Create order via Shopify API
        try:
            created_order = self.shopify_client.create_order(order_payload)
            
            self.logger.log_order_attempt(
                customer=customer,
                products=prepared_products,
                success=True,
                order_id=str(created_order.get("id", "")),
                api_response=created_order
            )
            
            return created_order
        
        except ShopifyAPIError as e:
            self.logger.log_order_attempt(
                customer=customer,
                products=prepared_products,
                success=False,
                error=str(e)
            )
            return None
    
    def create_orders_batch(
        self,
        orders: List[Dict],
        batch_size: Optional[int] = None,
        delay_between_batches: float = 1.0
    ) -> Dict:
        """
        Create multiple orders in batches.
        
        Args:
            orders: List of order dictionaries, each with 'customer' and 'products' keys
            batch_size: Number of orders per batch (defaults to Config.BATCH_SIZE)
            delay_between_batches: Delay in seconds between batches
            
        Returns:
            Dictionary with summary statistics
        """
        batch_size = batch_size or Config.BATCH_SIZE
        total_orders = len(orders)
        successful = 0
        failed = 0
        
        print(f"Processing {total_orders} orders in batches of {batch_size}...")
        
        for i in range(0, total_orders, batch_size):
            batch = orders[i:i + batch_size]
            batch_num = (i // batch_size) + 1
            total_batches = (total_orders + batch_size - 1) // batch_size
            
            print(f"\nProcessing batch {batch_num}/{total_batches} ({len(batch)} orders)...")
            
            for j, order_data in enumerate(batch):
                customer = order_data.get("customer", {})
                products = order_data.get("products", [])
                tags = order_data.get("tags")
                note = order_data.get("note")
                
                order_num = i + j + 1
                print(f"  [{order_num}/{total_orders}] Creating order for {customer.get('email', 'Unknown')}...")
                
                result = self.create_order(
                    customer=customer,
                    products=products,
                    tags=tags,
                    note=note
                )
                
                if result:
                    successful += 1
                    print(f"    ✓ Success - Order ID: {result.get('id')}")
                else:
                    failed += 1
                    print(f"    ✗ Failed")
            
            # Delay between batches (except for last batch)
            if i + batch_size < total_orders:
                time.sleep(delay_between_batches)
        
        summary = {
            "total": total_orders,
            "successful": successful,
            "failed": failed,
            "success_rate": (successful / total_orders * 100) if total_orders > 0 else 0
        }
        
        print(f"\n{'='*60}")
        print(f"Batch processing complete!")
        print(f"  Total: {summary['total']}")
        print(f"  Successful: {summary['successful']}")
        print(f"  Failed: {summary['failed']}")
        print(f"  Success Rate: {summary['success_rate']:.2f}%")
        print(f"{'='*60}")
        
        return summary
    
    def get_summary(self) -> Dict:
        """Get summary of all order creation attempts."""
        return self.logger.get_summary()
    
    def export_summary(self, output_file: Optional[str] = None):
        """Export summary to file."""
        self.logger.export_summary(output_file)

