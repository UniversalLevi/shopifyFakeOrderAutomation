"""
Script to fetch products from Shopify store and update sample data files.
"""
import json
from shopify_client import ShopifyClient, ShopifyAPIError
from config import Config


def fetch_and_display_products():
    """Fetch all products from the store and display them."""
    print("Fetching products from your Shopify store...")
    print(f"Store: {Config.SHOPIFY_STORE_URL}")
    print()
    
    try:
        client = ShopifyClient()
        
        # Get all products
        print("Fetching all products...")
        products = client.get_all_products()
        
        if not products:
            print("No products found in your store.")
            return None
        
        print(f"\nFound {len(products)} product(s) in your store:\n")
        
        all_products_data = []
        
        for product in products:
            product_title = product.get("title", "Untitled")
            product_id = product.get("id", "N/A")
            variants = product.get("variants", [])
            
            print(f"Product: {product_title} (ID: {product_id})")
            print(f"  Variants: {len(variants)}")
            
            product_data = {
                "product_id": product_id,
                "product_title": product_title,
                "variants": []
            }
            
            for variant in variants:
                variant_id = variant.get("id", "N/A")
                variant_title = variant.get("title", "Default")
                price = variant.get("price", "0.00")
                sku = variant.get("sku", "")
                
                print(f"    - Variant: {variant_title} (ID: {variant_id}, Price: ${price}, SKU: {sku})")
                
                product_data["variants"].append({
                    "variant_id": variant_id,
                    "title": variant_title,
                    "price": price,
                    "sku": sku
                })
            
            all_products_data.append(product_data)
            print()
        
        return all_products_data
        
    except ShopifyAPIError as e:
        print(f"Error fetching products: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None


def update_sample_files(products_data):
    """Update sample data files with real variant IDs."""
    if not products_data:
        print("No products data to update sample files.")
        return
    
    # Get first product's first variant for sample data
    if products_data and products_data[0].get("variants"):
        first_variant = products_data[0]["variants"][0]
        first_variant_id = first_variant["variant_id"]
        
        # If there are multiple variants, use the second one too
        second_variant_id = None
        if len(products_data[0]["variants"]) > 1:
            second_variant_id = products_data[0]["variants"][1]["variant_id"]
        elif len(products_data) > 1 and products_data[1].get("variants"):
            second_variant_id = products_data[1]["variants"][0]["variant_id"]
        
        print(f"\nUpdating sample data files with real variant IDs...")
        print(f"Using variant ID: {first_variant_id}")
        if second_variant_id:
            print(f"Using variant ID: {second_variant_id}")
        print()
        
        # Update sample_orders.json
        try:
            with open("sample_data/sample_orders.json", "r", encoding="utf-8") as f:
                orders_data = json.load(f)
            
            # Update first order's products
            if orders_data.get("orders") and len(orders_data["orders"]) > 0:
                first_order = orders_data["orders"][0]
                if first_order.get("products") and len(first_order["products"]) > 0:
                    first_order["products"][0]["variant_id"] = first_variant_id
                    if len(first_order["products"]) > 1 and second_variant_id:
                        first_order["products"][1]["variant_id"] = second_variant_id
            
            # Update second order if it exists and uses product_name
            if len(orders_data.get("orders", [])) > 1:
                second_order = orders_data["orders"][1]
                if second_order.get("products"):
                    for product in second_order["products"]:
                        if "product_name" in product:
                            # Replace product_name with variant_id
                            product["variant_id"] = first_variant_id
                            product.pop("product_name", None)
            
            with open("sample_data/sample_orders.json", "w", encoding="utf-8") as f:
                json.dump(orders_data, f, indent=2, ensure_ascii=False)
            
            print("✅ Updated sample_data/sample_orders.json")
        
        except Exception as e:
            print(f"⚠️  Error updating sample_orders.json: {e}")
        
        # Update sample_products.json
        try:
            products_list = [
                {"variant_id": first_variant_id, "quantity": 1}
            ]
            if second_variant_id:
                products_list.append({"variant_id": second_variant_id, "quantity": 2})
            
            with open("sample_data/sample_products.json", "w", encoding="utf-8") as f:
                json.dump(products_list, f, indent=2, ensure_ascii=False)
            
            print("✅ Updated sample_data/sample_products.json")
        
        except Exception as e:
            print(f"⚠️  Error updating sample_products.json: {e}")
        
        # Update sample_products.csv
        try:
            import csv
            with open("sample_data/sample_products.csv", "w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["variant_id", "quantity"])
                writer.writerow([first_variant_id, 1])
                if second_variant_id:
                    writer.writerow([second_variant_id, 2])
            
            print("✅ Updated sample_data/sample_products.csv")
        
        except Exception as e:
            print(f"⚠️  Error updating sample_products.csv: {e}")
        
        print("\n✅ Sample data files updated with real variant IDs from your store!")
        print("\nYou can now run: python main.py --orders sample_data/sample_orders.json")
    
    else:
        print("⚠️  No variants found in products. Cannot update sample files.")


def main():
    """Main function."""
    print("=" * 60)
    print("Shopify Store Products Fetcher")
    print("=" * 60)
    print()
    
    try:
        Config.validate()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        return
    
    products_data = fetch_and_display_products()
    
    if products_data:
        # Save full products data to a file for reference
        try:
            with open("store_products.json", "w", encoding="utf-8") as f:
                json.dump(products_data, f, indent=2, ensure_ascii=False)
            print(f"✅ Full products data saved to store_products.json")
        except Exception as e:
            print(f"⚠️  Could not save products data: {e}")
        
        # Update sample files
        update_sample_files(products_data)


if __name__ == "__main__":
    main()

