"""
Script to generate and create 1000 realistic orders in your Shopify store.
Generates diverse customer data and product combinations.
"""
import json
import random
from faker import Faker
from shopify_client import ShopifyClient, ShopifyAPIError
from order_creator import OrderCreator
from config import Config
from datetime import datetime

# Initialize Faker for realistic data generation
fake = Faker()
Faker.seed(42)  # For reproducible results


def generate_customer():
    """Generate a realistic customer with all required fields."""
    # Generate realistic name
    first_name = fake.first_name()
    last_name = fake.last_name()
    full_name = f"{first_name} {last_name}"
    
    # Generate email based on name
    email = f"{first_name.lower()}.{last_name.lower()}@{fake.domain_name()}"
    
    # Generate phone number
    phone = fake.phone_number()
    # Clean phone to digits only
    phone_clean = ''.join(filter(str.isdigit, phone))[:10]
    if len(phone_clean) < 10:
        phone_clean = fake.numerify('##########')
    
    # Generate address
    street_address = fake.street_address()
    city = fake.city()
    state = fake.state_abbr()
    zip_code = fake.zipcode()
    country = "United States"
    
    return {
        "name": full_name,
        "email": email,
        "phone": phone_clean,
        "address": street_address,
        "city": city,
        "state": state,
        "zip": zip_code,
        "country": country
    }


def generate_order_tags():
    """Generate random tags for orders."""
    campaign_tags = ["summer-sale", "winter-collection", "flash-sale", "new-arrival", 
                     "clearance", "holiday-special", "member-exclusive", "referral-bonus"]
    return random.sample(campaign_tags, random.randint(1, 3))


def generate_order_note():
    """Generate a random order note."""
    notes = [
        "Please leave at front door",
        "Ring doorbell on delivery",
        "Call before delivery",
        "Leave with neighbor if not home",
        "No signature required",
        "Handle with care",
        "Gift wrap requested",
        "Rush delivery",
        "Standard delivery",
        ""
    ]
    return random.choice(notes)


def load_store_products():
    """Load products from store or created_products.json."""
    products = []
    
    # Try to load from created_products.json first
    try:
        with open("created_products.json", "r", encoding="utf-8") as f:
            created_products = json.load(f)
            for product in created_products:
                products.append({
                    "variant_id": product.get("variant_id"),
                    "product_title": product.get("product_title")
                })
        print(f"Loaded {len(products)} products from created_products.json")
        return products
    except FileNotFoundError:
        pass
    
    # If not found, fetch from store
    try:
        print("Fetching products from store...")
        client = ShopifyClient()
        store_products = client.get_all_products()
        
        for product in store_products:
            variants = product.get("variants", [])
            for variant in variants:
                products.append({
                    "variant_id": variant.get("id"),
                    "product_title": product.get("title", "")
                })
        
        print(f"Loaded {len(products)} product variants from store")
        return products
    except Exception as e:
        print(f"Error loading products: {e}")
        return []


def generate_order_mapping(products, num_orders=1000):
    """
    Generate order mappings for bulk order creation.
    
    Args:
        products: List of product dictionaries with variant_id
        num_orders: Number of orders to generate
        
    Returns:
        List of order dictionaries
    """
    if not products:
        print("No products available. Cannot generate orders.")
        return []
    
    orders = []
    
    print(f"Generating {num_orders} order mappings...")
    
    for i in range(num_orders):
        # Generate customer
        customer = generate_customer()
        
        # Generate 1-4 products per order (weighted towards 1-2 products)
        num_products = random.choices(
            [1, 2, 3, 4],
            weights=[40, 35, 20, 5]  # Most orders have 1-2 products
        )[0]
        
        # Select random products
        selected_products = random.sample(products, min(num_products, len(products)))
        
        order_products = []
        for product in selected_products:
            # Quantity between 1-3 (weighted towards 1)
            quantity = random.choices([1, 2, 3], weights=[70, 25, 5])[0]
            order_products.append({
                "variant_id": product["variant_id"],
                "quantity": quantity
            })
        
        # Generate tags and notes
        tags = generate_order_tags()
        note = generate_order_note()
        
        orders.append({
            "customer": customer,
            "products": order_products,
            "tags": tags,
            "note": note
        })
        
        # Progress indicator
        if (i + 1) % 100 == 0:
            print(f"  Generated {i + 1}/{num_orders} orders...")
    
    return orders


def save_orders_to_file(orders, filename="bulk_orders.json"):
    """Save generated orders to a JSON file."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump({"orders": orders}, f, indent=2, ensure_ascii=False)
        print(f"\n✅ Saved {len(orders)} orders to {filename}")
        return True
    except Exception as e:
        print(f"❌ Error saving orders to file: {e}")
        return False


def main():
    """Main function."""
    print("=" * 70)
    print("Shopify Bulk Order Generator - 1000 Orders")
    print("=" * 70)
    print()
    
    # Validate configuration
    try:
        Config.validate()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        return
    
    # Load products from store
    products = load_store_products()
    
    if not products:
        print("❌ No products found. Please run create_store_products.py first or ensure products exist in your store.")
        return
    
    print(f"\n✅ Found {len(products)} product variants available")
    print()
    
    # Generate order mappings
    num_orders = 1000
    orders = generate_order_mapping(products, num_orders)
    
    if not orders:
        print("❌ Failed to generate orders")
        return
    
    # Save orders to file
    save_orders_to_file(orders, "bulk_orders.json")
    
    # Ask user if they want to create orders now
    print("\n" + "=" * 70)
    print("Order Generation Complete!")
    print("=" * 70)
    print(f"\nGenerated {len(orders)} orders with realistic customer data.")
    print(f"\nOrders saved to: bulk_orders.json")
    print(f"\nTo create these orders in your Shopify store, run:")
    print(f"  python main.py --orders bulk_orders.json --batch-size 20 --delay 2.0")
    print()
    
    # Option to create orders immediately
    create_now = input("Would you like to create these orders now? (yes/no): ").strip().lower()
    
    if create_now in ['yes', 'y']:
        print("\n" + "=" * 70)
        print("Creating orders in Shopify store...")
        print("=" * 70)
        print()
        
        creator = OrderCreator()
        
        # Create orders in batches
        summary = creator.create_orders_batch(
            orders=orders,
            batch_size=20,  # Conservative batch size
            delay_between_batches=2.0  # 2 second delay between batches
        )
        
        # Export summary
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        summary_file = f"logs/bulk_order_summary_{timestamp}.json"
        creator.export_summary(summary_file)
        
        print(f"\n✅ Bulk order creation complete!")
        print(f"   Summary saved to: {summary_file}")
    else:
        print("\nOrders are ready to be created when you're ready.")
        print("Run: python main.py --orders bulk_orders.json")


if __name__ == "__main__":
    try:
        import faker
    except ImportError:
        print("❌ Error: 'faker' library is required.")
        print("   Install it with: pip install faker")
        exit(1)
    
    main()

