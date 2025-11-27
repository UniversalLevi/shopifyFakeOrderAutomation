"""
Script to create sample products in your Shopify store.
"""
import json
from shopify_client import ShopifyClient, ShopifyAPIError
from config import Config


def create_product(client, title, price, sku=None, description=""):
    """
    Create a product in Shopify store.
    
    Args:
        client: ShopifyClient instance
        title: Product title
        price: Product price (as string, e.g., "29.99")
        sku: Optional SKU
        description: Optional product description
        
    Returns:
        Created product data or None if failed
    """
    product_data = {
        "title": title,
        "body_html": description,
        "vendor": "Sample Vendor",
        "product_type": "Apparel",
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
    
    # Sample products to create
    sample_products = [
        {
            "title": "T-Shirt - Small",
            "price": "29.99",
            "sku": "TSHIRT-SM",
            "description": "Comfortable cotton t-shirt, small size"
        },
        {
            "title": "T-Shirt - Medium",
            "price": "29.99",
            "sku": "TSHIRT-MD",
            "description": "Comfortable cotton t-shirt, medium size"
        },
        {
            "title": "T-Shirt - Large",
            "price": "29.99",
            "sku": "TSHIRT-LG",
            "description": "Comfortable cotton t-shirt, large size"
        },
        {
            "title": "Hoodie - Black",
            "price": "49.99",
            "sku": "HOODIE-BLK",
            "description": "Warm and cozy black hoodie"
        },
        {
            "title": "Jeans - Blue",
            "price": "59.99",
            "sku": "JEANS-BLU",
            "description": "Classic blue denim jeans"
        }
    ]
    
    print(f"Creating {len(sample_products)} sample products...")
    print()
    
    created_products = []
    
    for product_info in sample_products:
        product = create_product(
            client=client,
            title=product_info["title"],
            price=product_info["price"],
            sku=product_info.get("sku"),
            description=product_info.get("description", "")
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

