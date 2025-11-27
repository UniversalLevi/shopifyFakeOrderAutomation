"""
Shopify API client with rate limiting, retry logic, and error handling.
"""
import time
import re
import requests
from typing import Dict, List, Optional, Any
from config import Config


class ShopifyAPIError(Exception):
    """Custom exception for Shopify API errors."""
    pass


class ShopifyClient:
    """Client for interacting with Shopify Admin API."""
    
    def __init__(self):
        """Initialize the Shopify client."""
        Config.validate()
        self.access_token = Config.SHOPIFY_ACCESS_TOKEN
        self.base_url = Config.get_api_base_url()
        self.session = requests.Session()
        self.session.headers.update({
            "X-Shopify-Access-Token": self.access_token,
            "Content-Type": "application/json"
        })
        self.last_request_time = 0
        self.min_request_interval = 1.0 / Config.REQUESTS_PER_SECOND
    
    def _rate_limit(self):
        """Enforce rate limiting between requests."""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last_request
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _handle_rate_limit(self, response: requests.Response):
        """Handle Shopify rate limit response."""
        if response.status_code == 429:
            retry_after = int(response.headers.get("Retry-After", 2))
            time.sleep(retry_after)
            return True
        return False
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict] = None,
        params: Optional[Dict] = None,
        retry_count: int = 0
    ) -> requests.Response:
        """
        Make an HTTP request to Shopify API with retry logic.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (e.g., '/orders.json')
            data: Request body data
            params: Query parameters
            retry_count: Current retry attempt number
            
        Returns:
            Response object
            
        Raises:
            ShopifyAPIError: If request fails after all retries
        """
        self._rate_limit()
        
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url, params=params, timeout=30)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, timeout=30)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            # Handle rate limiting
            if self._handle_rate_limit(response):
                if retry_count < Config.MAX_RETRY_ATTEMPTS:
                    return self._make_request(method, endpoint, data, params, retry_count + 1)
            
            # Handle other errors
            if response.status_code >= 400:
                error_msg = f"API Error {response.status_code}: {response.text}"
                
                # Retry on server errors (5xx) or rate limits
                if response.status_code >= 500 or response.status_code == 429:
                    if retry_count < Config.MAX_RETRY_ATTEMPTS:
                        delay = Config.RETRY_INITIAL_DELAY * (Config.RETRY_BACKOFF_FACTOR ** retry_count)
                        time.sleep(delay)
                        return self._make_request(method, endpoint, data, params, retry_count + 1)
                
                raise ShopifyAPIError(error_msg)
            
            return response
            
        except requests.exceptions.Timeout:
            if retry_count < Config.MAX_RETRY_ATTEMPTS:
                delay = Config.RETRY_INITIAL_DELAY * (Config.RETRY_BACKOFF_FACTOR ** retry_count)
                time.sleep(delay)
                return self._make_request(method, endpoint, data, params, retry_count + 1)
            raise ShopifyAPIError("Request timeout after all retry attempts")
        
        except requests.exceptions.RequestException as e:
            if retry_count < Config.MAX_RETRY_ATTEMPTS:
                delay = Config.RETRY_INITIAL_DELAY * (Config.RETRY_BACKOFF_FACTOR ** retry_count)
                time.sleep(delay)
                return self._make_request(method, endpoint, data, params, retry_count + 1)
            raise ShopifyAPIError(f"Request failed: {str(e)}")
    
    def create_order(self, order_data: Dict) -> Dict:
        """
        Create an order in Shopify.
        
        Args:
            order_data: Order payload dictionary
            
        Returns:
            Created order data from Shopify
        """
        response = self._make_request("POST", "/orders.json", data={"order": order_data})
        return response.json()["order"]
    
    def get_product_variant(self, variant_id: int) -> Optional[Dict]:
        """
        Get product variant details by ID.
        
        Args:
            variant_id: Shopify variant ID
            
        Returns:
            Variant data or None if not found
        """
        try:
            response = self._make_request("GET", f"/variants/{variant_id}.json")
            return response.json()["variant"]
        except ShopifyAPIError:
            return None
    
    def search_products(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for products by name.
        
        Args:
            query: Product name or search query
            limit: Maximum number of results
            
        Returns:
            List of matching products
        """
        params = {
            "title": query,
            "limit": limit
        }
        
        try:
            response = self._make_request("GET", "/products.json", params=params)
            products = response.json().get("products", [])
            return products
        except ShopifyAPIError:
            return []
    
    def get_all_products(self, limit: int = 250) -> List[Dict]:
        """
        Get all products from the store.
        
        Args:
            limit: Number of products per page (max 250)
            
        Returns:
            List of all products
        """
        all_products = []
        page_info = None
        
        while True:
            params = {"limit": limit}
            if page_info:
                params["page_info"] = page_info
            
            try:
                response = self._make_request("GET", "/products.json", params=params)
                data = response.json()
                products = data.get("products", [])
                all_products.extend(products)
                
                # Check for pagination via Link header
                link_header = response.headers.get("Link", "")
                if "rel=\"next\"" not in link_header:
                    break
                
                # Extract page_info from Link header
                # Format: <https://...?page_info=...>; rel="next"
                next_match = re.search(r'<[^>]*page_info=([^&>]+)', link_header)
                if next_match:
                    page_info = next_match.group(1)
                else:
                    break
                
                if len(products) < limit:
                    break
                    
            except ShopifyAPIError:
                break
        
        return all_products

