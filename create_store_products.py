"""
Script to create sample products in your Shopify store.
"""
import json
from shopify_client import ShopifyClient, ShopifyAPIError
from config import Config


def create_product(client, title, price, sku=None, description="", product_type="Apparel"):
    """
    Create a product in Shopify store.
    
    Args:
        client: ShopifyClient instance
        title: Product title
        price: Product price (as string, e.g., "29.99")
        sku: Optional SKU
        description: Optional product description
        product_type: Product type/category
        
    Returns:
        Created product data or None if failed
    """
    product_data = {
        "title": title,
        "body_html": description,
        "vendor": "Premium Store",
        "product_type": product_type,
        "variants": [
            {
                "price": price,
                "inventory_management": None,  # No inventory tracking
                "inventory_policy": "deny"
            }
        ]
    }
    
    if sku:
        product_data["variants"][0]["sku"] = sku
    
    try:
        response = client._make_request("POST", "/products.json", data={"product": product_data})
        product = response.json()["product"]
        print(f"✅ Created product: {title} (ID: {product.get('id')}, Variant ID: {product.get('variants', [{}])[0].get('id')})")
        return product
    except ShopifyAPIError as e:
        print(f"❌ Failed to create product '{title}': {e}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error creating product '{title}': {str(e)}")
        return None


def main():
    """Main function."""
    print("=" * 60)
    print("Shopify Store Product Creator")
    print("=" * 60)
    print()
    
    try:
        Config.validate()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        return
    
    # Check if we have write_products permission by trying to create a product
    print("This script will create sample products in your store.")
    print("Make sure your API token has 'write_products' permission.")
    print()
    
    client = ShopifyClient()
    
    # 75 Genuine-looking products across various categories
    sample_products = [
        # Clothing - T-Shirts
        {"title": "Classic Cotton T-Shirt - Black", "price": "24.99", "sku": "TSHIRT-BLK", "description": "Premium 100% cotton t-shirt, perfect for everyday wear. Soft, breathable fabric with a comfortable fit.", "type": "Apparel"},
        {"title": "Classic Cotton T-Shirt - White", "price": "24.99", "sku": "TSHIRT-WHT", "description": "Premium 100% cotton t-shirt in crisp white. Versatile and timeless design.", "type": "Apparel"},
        {"title": "Classic Cotton T-Shirt - Navy", "price": "24.99", "sku": "TSHIRT-NVY", "description": "Premium 100% cotton t-shirt in classic navy blue. Perfect for any occasion.", "type": "Apparel"},
        {"title": "Classic Cotton T-Shirt - Gray", "price": "24.99", "sku": "TSHIRT-GRY", "description": "Premium 100% cotton t-shirt in versatile gray. Essential wardrobe staple.", "type": "Apparel"},
        {"title": "V-Neck T-Shirt - Black", "price": "26.99", "sku": "VNECK-BLK", "description": "Stylish V-neck t-shirt in black. Perfect for layering or wearing alone.", "type": "Apparel"},
        {"title": "V-Neck T-Shirt - White", "price": "26.99", "sku": "VNECK-WHT", "description": "Classic V-neck t-shirt in white. Clean and sophisticated look.", "type": "Apparel"},
        
        # Clothing - Hoodies & Sweatshirts
        {"title": "Premium Pullover Hoodie - Black", "price": "59.99", "sku": "HOODIE-BLK", "description": "Cozy pullover hoodie with soft fleece lining. Perfect for cool weather.", "type": "Apparel"},
        {"title": "Premium Pullover Hoodie - Gray", "price": "59.99", "sku": "HOODIE-GRY", "description": "Comfortable pullover hoodie in heather gray. Features adjustable drawstring hood.", "type": "Apparel"},
        {"title": "Premium Pullover Hoodie - Navy", "price": "59.99", "sku": "HOODIE-NVY", "description": "Warm pullover hoodie in navy blue. Kangaroo pocket for convenience.", "type": "Apparel"},
        {"title": "Zip-Up Hoodie - Black", "price": "64.99", "sku": "ZIPHOOD-BLK", "description": "Full-zip hoodie in black. Easy to layer and adjust for temperature.", "type": "Apparel"},
        {"title": "Crew Neck Sweatshirt - Charcoal", "price": "49.99", "sku": "CREW-CHAR", "description": "Classic crew neck sweatshirt in charcoal. Soft and comfortable.", "type": "Apparel"},
        {"title": "Crew Neck Sweatshirt - Burgundy", "price": "49.99", "sku": "CREW-BURG", "description": "Stylish crew neck sweatshirt in rich burgundy. Perfect for casual wear.", "type": "Apparel"},
        
        # Clothing - Pants & Jeans
        {"title": "Slim Fit Jeans - Dark Blue", "price": "79.99", "sku": "JEANS-DBLU", "description": "Classic slim fit jeans in dark blue wash. Comfortable stretch denim.", "type": "Apparel"},
        {"title": "Slim Fit Jeans - Light Blue", "price": "79.99", "sku": "JEANS-LBLU", "description": "Slim fit jeans in light blue wash. Perfect for casual occasions.", "type": "Apparel"},
        {"title": "Straight Leg Jeans - Black", "price": "79.99", "sku": "JEANS-BLK", "description": "Straight leg jeans in black. Versatile and timeless.", "type": "Apparel"},
        {"title": "Chino Pants - Khaki", "price": "69.99", "sku": "CHINO-KHA", "description": "Classic chino pants in khaki. Perfect for business casual or smart casual.", "type": "Apparel"},
        {"title": "Chino Pants - Navy", "price": "69.99", "sku": "CHINO-NVY", "description": "Versatile chino pants in navy. Comfortable and professional.", "type": "Apparel"},
        {"title": "Jogger Pants - Black", "price": "54.99", "sku": "JOGGER-BLK", "description": "Comfortable jogger pants in black. Elastic waistband and cuffed ankles.", "type": "Apparel"},
        {"title": "Jogger Pants - Gray", "price": "54.99", "sku": "JOGGER-GRY", "description": "Athletic-style jogger pants in gray. Perfect for active lifestyle.", "type": "Apparel"},
        
        # Clothing - Outerwear
        {"title": "Denim Jacket - Blue", "price": "89.99", "sku": "DENIM-JKT", "description": "Classic denim jacket in blue. Timeless style with button closure.", "type": "Apparel"},
        {"title": "Bomber Jacket - Black", "price": "99.99", "sku": "BOMBER-BLK", "description": "Stylish bomber jacket in black. Ribbed cuffs and hem.", "type": "Apparel"},
        {"title": "Windbreaker - Navy", "price": "74.99", "sku": "WIND-NVY", "description": "Lightweight windbreaker in navy. Water-resistant and breathable.", "type": "Apparel"},
        {"title": "Puffer Vest - Black", "price": "79.99", "sku": "PUFFER-VST", "description": "Warm puffer vest in black. Lightweight insulation for cool weather.", "type": "Apparel"},
        
        # Clothing - Shorts
        {"title": "Cargo Shorts - Khaki", "price": "49.99", "sku": "CARGO-KHA", "description": "Functional cargo shorts in khaki. Multiple pockets for storage.", "type": "Apparel"},
        {"title": "Athletic Shorts - Black", "price": "34.99", "sku": "ATH-SHORT", "description": "Comfortable athletic shorts in black. Moisture-wicking fabric.", "type": "Apparel"},
        {"title": "Chino Shorts - Navy", "price": "44.99", "sku": "CHINO-SHORT", "description": "Classic chino shorts in navy. Perfect for summer wear.", "type": "Apparel"},
        
        # Footwear
        {"title": "Classic Canvas Sneakers - White", "price": "59.99", "sku": "SNEAK-WHT", "description": "Timeless canvas sneakers in white. Comfortable and versatile.", "type": "Footwear"},
        {"title": "Classic Canvas Sneakers - Black", "price": "59.99", "sku": "SNEAK-BLK", "description": "Classic canvas sneakers in black. Durable rubber sole.", "type": "Footwear"},
        {"title": "Running Shoes - Gray", "price": "89.99", "sku": "RUN-GRY", "description": "Performance running shoes in gray. Cushioned sole for comfort.", "type": "Footwear"},
        {"title": "Leather Boots - Brown", "price": "129.99", "sku": "BOOT-BRN", "description": "Genuine leather boots in brown. Durable and stylish.", "type": "Footwear"},
        {"title": "Leather Boots - Black", "price": "129.99", "sku": "BOOT-BLK", "description": "Classic leather boots in black. Perfect for all seasons.", "type": "Footwear"},
        {"title": "Slip-On Loafers - Brown", "price": "79.99", "sku": "LOAFER-BRN", "description": "Comfortable slip-on loafers in brown leather. Casual elegance.", "type": "Footwear"},
        {"title": "Slip-On Loafers - Black", "price": "79.99", "sku": "LOAFER-BLK", "description": "Versatile slip-on loafers in black. Perfect for business casual.", "type": "Footwear"},
        
        # Accessories - Bags & Backpacks
        {"title": "Leather Messenger Bag - Brown", "price": "149.99", "sku": "MSG-BRN", "description": "Genuine leather messenger bag in brown. Multiple compartments.", "type": "Accessories"},
        {"title": "Leather Messenger Bag - Black", "price": "149.99", "sku": "MSG-BLK", "description": "Professional leather messenger bag in black. Perfect for work.", "type": "Accessories"},
        {"title": "Canvas Backpack - Navy", "price": "69.99", "sku": "BACKPACK-NVY", "description": "Durable canvas backpack in navy. Laptop compartment included.", "type": "Accessories"},
        {"title": "Canvas Backpack - Black", "price": "69.99", "sku": "BACKPACK-BLK", "description": "Stylish canvas backpack in black. Adjustable shoulder straps.", "type": "Accessories"},
        {"title": "Leather Wallet - Brown", "price": "39.99", "sku": "WALLET-BRN", "description": "Genuine leather wallet in brown. Multiple card slots and cash pocket.", "type": "Accessories"},
        {"title": "Leather Wallet - Black", "price": "39.99", "sku": "WALLET-BLK", "description": "Slim leather wallet in black. RFID blocking technology.", "type": "Accessories"},
        {"title": "Leather Belt - Brown", "price": "44.99", "sku": "BELT-BRN", "description": "Genuine leather belt in brown. Adjustable sizing.", "type": "Accessories"},
        {"title": "Leather Belt - Black", "price": "44.99", "sku": "BELT-BLK", "description": "Classic leather belt in black. Silver buckle.", "type": "Accessories"},
        
        # Accessories - Watches & Jewelry
        {"title": "Classic Leather Watch - Brown", "price": "129.99", "sku": "WATCH-BRN", "description": "Elegant leather strap watch in brown. Analog display with date.", "type": "Accessories"},
        {"title": "Classic Leather Watch - Black", "price": "129.99", "sku": "WATCH-BLK", "description": "Sophisticated leather strap watch in black. Water resistant.", "type": "Accessories"},
        {"title": "Stainless Steel Watch - Silver", "price": "149.99", "sku": "WATCH-SLV", "description": "Modern stainless steel watch in silver. Chronograph function.", "type": "Accessories"},
        {"title": "Sunglasses - Black Frame", "price": "79.99", "sku": "SUNGLASS-BLK", "description": "Stylish sunglasses with black frame. UV protection lenses.", "type": "Accessories"},
        {"title": "Sunglasses - Aviator", "price": "89.99", "sku": "SUNGLASS-AVI", "description": "Classic aviator sunglasses. Polarized lenses for glare reduction.", "type": "Accessories"},
        
        # Electronics
        {"title": "Wireless Bluetooth Earbuds", "price": "79.99", "sku": "EARBUDS", "description": "Premium wireless earbuds with noise cancellation. 8-hour battery life.", "type": "Electronics"},
        {"title": "Portable Power Bank 10000mAh", "price": "34.99", "sku": "POWERBANK", "description": "High-capacity power bank. Fast charging for smartphones and tablets.", "type": "Electronics"},
        {"title": "USB-C Charging Cable 6ft", "price": "19.99", "sku": "CABLE-USB", "description": "Durable USB-C charging cable. Fast charging compatible.", "type": "Electronics"},
        {"title": "Phone Case - Clear", "price": "24.99", "sku": "CASE-CLR", "description": "Protective clear phone case. Shock-absorbing material.", "type": "Electronics"},
        {"title": "Phone Case - Black", "price": "24.99", "sku": "CASE-BLK", "description": "Sleek black phone case. Raised edges for screen protection.", "type": "Electronics"},
        {"title": "Wireless Charging Pad", "price": "39.99", "sku": "CHARGER-PAD", "description": "Qi-compatible wireless charging pad. Fast charging support.", "type": "Electronics"},
        {"title": "Bluetooth Speaker", "price": "59.99", "sku": "SPEAKER", "description": "Portable Bluetooth speaker. Waterproof and shockproof design.", "type": "Electronics"},
        {"title": "Laptop Stand - Aluminum", "price": "49.99", "sku": "LAPTOP-STD", "description": "Ergonomic aluminum laptop stand. Adjustable height and angle.", "type": "Electronics"},
        
        # Home & Living
        {"title": "Ceramic Coffee Mug - White", "price": "14.99", "sku": "MUG-WHT", "description": "Classic ceramic coffee mug in white. 12oz capacity.", "type": "Home"},
        {"title": "Ceramic Coffee Mug - Black", "price": "14.99", "sku": "MUG-BLK", "description": "Elegant ceramic coffee mug in black. Dishwasher safe.", "type": "Home"},
        {"title": "Stainless Steel Water Bottle", "price": "29.99", "sku": "BOTTLE", "description": "Insulated stainless steel water bottle. Keeps drinks cold for 24 hours.", "type": "Home"},
        {"title": "Yoga Mat - Purple", "price": "39.99", "sku": "YOGA-PUR", "description": "Non-slip yoga mat in purple. Extra thick for comfort.", "type": "Home"},
        {"title": "Yoga Mat - Blue", "price": "39.99", "sku": "YOGA-BLU", "description": "Premium yoga mat in blue. Eco-friendly material.", "type": "Home"},
        {"title": "Throw Pillow - Gray", "price": "24.99", "sku": "PILLOW-GRY", "description": "Soft decorative throw pillow in gray. 18x18 inches.", "type": "Home"},
        {"title": "Throw Pillow - Navy", "price": "24.99", "sku": "PILLOW-NVY", "description": "Cozy throw pillow in navy. Perfect for sofa or bed.", "type": "Home"},
        {"title": "Desk Organizer - Black", "price": "34.99", "sku": "ORGANIZER", "description": "Modern desk organizer in black. Multiple compartments for office supplies.", "type": "Home"},
        {"title": "LED Desk Lamp", "price": "49.99", "sku": "LAMP-LED", "description": "Adjustable LED desk lamp. Multiple brightness levels and color temperatures.", "type": "Home"},
        {"title": "Wall Clock - Modern", "price": "44.99", "sku": "CLOCK", "description": "Sleek modern wall clock. Silent quartz movement.", "type": "Home"},
        
        # Sports & Fitness
        {"title": "Resistance Bands Set", "price": "29.99", "sku": "BANDS", "description": "Set of 5 resistance bands with different resistance levels. Includes door anchor.", "type": "Sports"},
        {"title": "Jump Rope - Adjustable", "price": "19.99", "sku": "ROPE", "description": "Adjustable length jump rope. Lightweight and durable.", "type": "Sports"},
        {"title": "Foam Roller - Blue", "price": "34.99", "sku": "ROLLER", "description": "High-density foam roller in blue. Perfect for muscle recovery.", "type": "Sports"},
        {"title": "Dumbbells Set - 10lb", "price": "49.99", "sku": "DUMB-10", "description": "Pair of 10lb adjustable dumbbells. Ergonomic grip design.", "type": "Sports"},
        {"title": "Gym Towel - Microfiber", "price": "16.99", "sku": "TOWEL", "description": "Quick-dry microfiber gym towel. Compact and absorbent.", "type": "Sports"},
        
        # Books & Media
        {"title": "Notebook - Lined", "price": "12.99", "sku": "NOTE-LINED", "description": "Hardcover lined notebook. 200 pages, perfect for journaling.", "type": "Office"},
        {"title": "Notebook - Grid", "price": "12.99", "sku": "NOTE-GRID", "description": "Hardcover grid notebook. Ideal for sketches and notes.", "type": "Office"},
        {"title": "Pen Set - Black Ink", "price": "19.99", "sku": "PEN-SET", "description": "Premium pen set with black ink. Includes 3 pens with different tip sizes.", "type": "Office"},
        {"title": "Desk Calendar 2024", "price": "24.99", "sku": "CALENDAR", "description": "Desktop calendar for 2024. Spiral-bound with monthly views.", "type": "Office"},
        
        # Personal Care
        {"title": "Travel Toiletry Bag", "price": "29.99", "sku": "TOILETRY", "description": "Waterproof travel toiletry bag. Multiple compartments and hanging hook.", "type": "Personal Care"},
        {"title": "Shaving Kit - Premium", "price": "49.99", "sku": "SHAVE-KIT", "description": "Complete shaving kit with razor, brush, and stand. Premium quality.", "type": "Personal Care"},
        {"title": "Grooming Set", "price": "39.99", "sku": "GROOM", "description": "Complete grooming set with scissors, comb, and case. Professional quality.", "type": "Personal Care"}
    ]
    
    print(f"Creating {len(sample_products)} diverse products across multiple categories...")
    print("Categories include: Apparel, Footwear, Accessories, Electronics, Home, Sports, Office, Personal Care")
    print()
    
    created_products = []
    
    for product_info in sample_products:
        product = create_product(
            client=client,
            title=product_info["title"],
            price=product_info["price"],
            sku=product_info.get("sku"),
            description=product_info.get("description", ""),
            product_type=product_info.get("type", "Apparel")
        )
        
        if product:
            created_products.append(product)
    
    print()
    print("=" * 60)
    print(f"Created {len(created_products)} out of {len(sample_products)} products")
    print("=" * 60)
    
    if created_products:
        # Save created products info
        products_info = []
        for product in created_products:
            variant = product.get("variants", [{}])[0]
            products_info.append({
                "product_id": product.get("id"),
                "product_title": product.get("title"),
                "variant_id": variant.get("id"),
                "price": variant.get("price"),
                "sku": variant.get("sku")
            })
        
        try:
            with open("created_products.json", "w", encoding="utf-8") as f:
                json.dump(products_info, f, indent=2, ensure_ascii=False)
            print(f"\n✅ Product information saved to created_products.json")
        except Exception as e:
            print(f"\n⚠️  Could not save products info: {e}")
        
        print("\nYou can now use these variant IDs in your order data files.")


if __name__ == "__main__":
    main()

