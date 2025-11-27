# Shopify Automated Order Creator

A Python automation system for creating Shopify orders programmatically via the Admin API. Supports multiple customers, multiple products, Cash on Delivery (COD), automatic retries, and comprehensive logging.

## Features

- **Multi-Customer Support**: Process hundreds or thousands of customers in batches
- **Multi-Product Support**: Each order can include multiple products with different quantities
- **Cash on Delivery (COD)**: Automatically sets orders to `financial_status: pending`
- **Automatic Retries**: Exponential backoff retry logic for failed requests
- **Rate Limiting**: Built-in rate limit handling to respect Shopify API limits
- **Comprehensive Logging**: JSON-based logging with success/failure tracking
- **Data Validation**: Validates customer and product data before order creation
- **Product Name Resolution**: Automatically finds variant IDs from product names
- **Flexible Data Input**: Supports CSV and JSON file formats

## Prerequisites

1. **Shopify Store Access**
   - Admin access to your Shopify store
   - A Custom App created under `Admin → Settings → Apps & sales channels → Develop apps`
   - Required permissions:
     - `write_orders`
     - `read_products`
   - Admin API Access Token
   - Store URL (e.g., `https://your-store.myshopify.com`)
   - API version (e.g., `2024-01`)

2. **Python Environment**
   - Python 3.7 or higher
   - pip package manager

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
```

4. Edit `.env` file with your Shopify credentials:
```env
SHOPIFY_ACCESS_TOKEN=your_access_token_here
SHOPIFY_STORE_URL=https://your-store.myshopify.com
SHOPIFY_API_VERSION=2024-01
```

## Usage

### Basic Usage

#### Option 1: Using Orders Mapping File (Recommended)

Create a JSON file with customer and product mappings:

```json
{
  "orders": [
    {
      "customer": {
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "1234567890",
        "address": "123 Main St",
        "city": "New York",
        "state": "NY",
        "zip": "10001",
        "country": "United States"
      },
      "products": [
        {
          "variant_id": 123456789,
          "quantity": 1
        },
        {
          "variant_id": 987654321,
          "quantity": 2
        }
      ],
      "tags": ["campaign-2024"],
      "note": "Special delivery instructions"
    }
  ]
}
```

Run the script:
```bash
python main.py --orders orders.json
```

#### Option 2: Using Separate Customer and Product Files

**customers.csv:**
```csv
name,email,phone,address,city,state,zip,country
John Doe,john@example.com,1234567890,123 Main St,New York,NY,10001,United States
Jane Smith,jane@example.com,0987654321,456 Oak Ave,Los Angeles,CA,90001,United States
```

**products.json:**
```json
[
  {
    "variant_id": 123456789,
    "quantity": 1
  },
  {
    "variant_id": 987654321,
    "quantity": 2
  }
]
```

Run the script:
```bash
python main.py --customers customers.csv --products products.json
```

### Advanced Options

```bash
python main.py --orders orders.json \
  --batch-size 20 \
  --delay 2.0 \
  --output summary_report.json
```

**Options:**
- `--orders <file>`: Path to orders mapping JSON file
- `--customers <file>`: Path to customers data file (CSV or JSON)
- `--products <file>`: Path to products data file (CSV or JSON)
- `--batch-size <number>`: Number of orders per batch (default: 10)
- `--delay <seconds>`: Delay between batches in seconds (default: 1.0)
- `--output <file>`: Output file for summary report (default: auto-generated)

### Using Product Names Instead of Variant IDs

If you don't have variant IDs, you can use product names. The system will automatically search for and resolve variant IDs:

```json
{
  "products": [
    {
      "product_name": "T-Shirt - Small",
      "quantity": 1
    }
  ]
}
```

**Note:** Product name matching is case-insensitive but should match the product title in Shopify.

## Data Formats

### Customer Data

Required fields:
- `name`: Customer full name
- `email`: Valid email address
- `phone`: Phone number (will be normalized)
- `address`: Street address
- `city`: City name
- `state`: State/Province
- `zip`: Postal/ZIP code
- `country`: Country name

### Product Data

Required fields (one of):
- `variant_id`: Shopify variant ID (integer)
- `product_name`: Product name (will be resolved to variant ID)

Optional fields:
- `quantity`: Quantity (default: 1)

## Logging

All order creation attempts are logged to `logs/order_logs.json` (or custom path specified in config).

Log format:
```json
[
  {
    "timestamp": "2024-01-15T10:30:00.000000",
    "success": true,
    "customer": {
      "name": "John Doe",
      "email": "john@example.com"
    },
    "products": [
      {
        "variant_id": 123456789,
        "quantity": 1
      }
    ],
    "order_id": "5678901234",
    "error": null,
    "api_response": {...}
  }
]
```

A summary report is automatically generated after each run with statistics:
- Total orders processed
- Successful orders
- Failed orders
- Success rate
- List of errors

## Error Handling

The system handles various error scenarios:

- **API Rate Limits (429)**: Automatically waits and retries
- **Invalid Variant IDs**: Logs error and skips the order
- **Missing Customer Data**: Validates and logs validation errors
- **Network Timeouts**: Retries with exponential backoff
- **Invalid API Token**: Fails fast with clear error message

## Configuration

Edit `.env` file or set environment variables:

```env
# Shopify API
SHOPIFY_ACCESS_TOKEN=your_token
SHOPIFY_STORE_URL=https://your-store.myshopify.com
SHOPIFY_API_VERSION=2024-01

# Retry Settings
MAX_RETRY_ATTEMPTS=3
RETRY_BACKOFF_FACTOR=2.0
RETRY_INITIAL_DELAY=1.0

# Rate Limiting
REQUESTS_PER_SECOND=2.0
BATCH_SIZE=10

# Logging
LOG_FILE=order_logs.json
LOG_DIR=logs

# Order Settings
SEND_ORDER_CONFIRMATION_EMAIL=false
DEFAULT_ORDER_TAGS=auto-created,COD
```

## Testing

**Important:** Always test on a Shopify development store first!

1. Create a test store or use a development store
2. Create a custom app with required permissions
3. Test with a single customer and single product
4. Verify orders appear correctly in Shopify admin
5. Check COD behavior (financial_status should be "pending")
6. Test error cases (invalid data, missing fields)

## Security Best Practices

- **Never commit `.env` file** to version control (already in `.gitignore`)
- Store API tokens securely
- Use minimal required Shopify permissions
- Rotate API tokens regularly
- Monitor logs for suspicious activity

## Troubleshooting

### "Configuration Error: SHOPIFY_ACCESS_TOKEN is required"
- Ensure `.env` file exists and contains all required variables
- Check that variable names match exactly (case-sensitive)

### "API Error 401: Unauthorized"
- Verify your access token is correct
- Check that the token has `write_orders` permission
- Ensure the token hasn't expired

### "Variant ID not found"
- Verify variant IDs exist in your Shopify store
- Check that products are active and not archived
- Use product names instead if you're unsure of variant IDs

### "Rate limit exceeded"
- Reduce `REQUESTS_PER_SECOND` in config
- Increase `--delay` between batches
- Reduce `--batch-size`

## License

This project is provided as-is for automation purposes. Use responsibly and in accordance with Shopify's API usage policies.

## Support

For issues or questions:
1. Check the logs in `logs/order_logs.json`
2. Review error messages in the console output
3. Verify your Shopify API credentials and permissions
4. Test with a single order first to isolate issues

