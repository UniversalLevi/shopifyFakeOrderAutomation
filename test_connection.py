"""
Simple script to test Shopify API connection.
"""
import sys
from config import Config
from shopify_client import ShopifyClient, ShopifyAPIError


def test_connection():
    """Test the Shopify API connection."""
    print("Testing Shopify API connection...")
    print(f"Store URL: {Config.SHOPIFY_STORE_URL}")
    print(f"API Version: {Config.SHOPIFY_API_VERSION}")
    print(f"Access Token: {'*' * 20}...{Config.SHOPIFY_ACCESS_TOKEN[-4:] if len(Config.SHOPIFY_ACCESS_TOKEN) > 4 else 'N/A'}")
    print()
    
    try:
        Config.validate()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        sys.exit(1)
    
    try:
        client = ShopifyClient()
        
        # Test by fetching products (read operation)
        print("Fetching products from store...")
        products = client.search_products("", limit=1)
        
        if products is not None:
            print("✅ Connection successful!")
            print(f"   Found {len(products)} product(s) in test query")
            if products:
                print(f"   Sample product: {products[0].get('title', 'N/A')}")
        else:
            print("⚠️  Connection established but no products found")
        
        print("\n✅ API connection test passed!")
        return True
        
    except ShopifyAPIError as e:
        print(f"❌ API Error: {e}")
        print("\nPlease check:")
        print("  - Your access token is correct")
        print("  - The token has 'read_products' permission")
        print("  - Your store URL is correct")
        sys.exit(1)
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    test_connection()

