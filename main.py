"""
Main entry point for Shopify Order Automation.
"""
import argparse
import sys
from pathlib import Path
from data_loader import DataLoader, DataLoadError
from order_creator import OrderCreator
from config import Config


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description="Shopify Automated Order Creator - Create COD orders programmatically"
    )
    
    parser.add_argument(
        "--customers",
        type=str,
        help="Path to customers data file (JSON or CSV)"
    )
    
    parser.add_argument(
        "--products",
        type=str,
        help="Path to products data file (JSON or CSV)"
    )
    
    parser.add_argument(
        "--orders",
        type=str,
        help="Path to orders mapping file (JSON) with customer and products"
    )
    
    parser.add_argument(
        "--batch-size",
        type=int,
        default=Config.BATCH_SIZE,
        help=f"Number of orders per batch (default: {Config.BATCH_SIZE})"
    )
    
    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Delay in seconds between batches (default: 1.0)"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        help="Output file for summary report"
    )
    
    args = parser.parse_args()
    
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        print("\nPlease ensure you have set the following environment variables:")
        print("  - SHOPIFY_ACCESS_TOKEN")
        print("  - SHOPIFY_STORE_URL")
        print("  - SHOPIFY_API_VERSION (optional, defaults to 2024-01)")
        sys.exit(1)
    
    # Initialize order creator
    creator = OrderCreator()
    
    # Load data
    orders_data = []
    
    if args.orders:
        # Load from orders mapping file
        try:
            orders_data = DataLoader.load_order_mappings_from_json(args.orders)
            print(f"Loaded {len(orders_data)} orders from {args.orders}")
        except DataLoadError as e:
            print(f"Error loading orders file: {e}")
            sys.exit(1)
    
    elif args.customers and args.products:
        # Load customers and products separately, create 1:1 mapping
        try:
            # Load customers
            if args.customers.endswith('.json'):
                customers = DataLoader.load_customers_from_json(args.customers)
            elif args.customers.endswith('.csv'):
                customers = DataLoader.load_customers_from_csv(args.customers)
            else:
                print(f"Unsupported file format for customers: {args.customers}")
                sys.exit(1)
            
            # Load products
            if args.products.endswith('.json'):
                products = DataLoader.load_products_from_json(args.products)
            elif args.products.endswith('.csv'):
                products = DataLoader.load_products_from_csv(args.products)
            else:
                print(f"Unsupported file format for products: {args.products}")
                sys.exit(1)
            
            # Create 1:1 mapping (each customer gets all products)
            # For more complex mappings, use the --orders option
            for customer in customers:
                orders_data.append({
                    "customer": customer,
                    "products": products
                })
            
            print(f"Loaded {len(customers)} customers and {len(products)} products")
            print(f"Created {len(orders_data)} order mappings (1:1)")
        
        except DataLoadError as e:
            print(f"Error loading data files: {e}")
            sys.exit(1)
    
    else:
        print("Error: You must provide either:")
        print("  --orders <file>  (orders mapping file)")
        print("  OR")
        print("  --customers <file> --products <file>  (separate customer and product files)")
        sys.exit(1)
    
    if not orders_data:
        print("No orders to process.")
        sys.exit(0)
    
    # Process orders
    try:
        summary = creator.create_orders_batch(
            orders=orders_data,
            batch_size=args.batch_size,
            delay_between_batches=args.delay
        )
        
        # Export summary
        if args.output:
            creator.export_summary(args.output)
        else:
            creator.export_summary()
        
        # Exit with appropriate code
        sys.exit(0 if summary["failed"] == 0 else 1)
    
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Exporting partial summary...")
        creator.export_summary()
        sys.exit(130)
    
    except Exception as e:
        print(f"\nFatal error: {e}")
        creator.export_summary()
        sys.exit(1)


if __name__ == "__main__":
    main()

