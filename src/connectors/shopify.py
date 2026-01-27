"""
Shopify Connector
Fetches customer data, order history, product views from Shopify stores
"""

from .base import BaseConnector, ConnectorConfig
from typing import List, Dict, Any
import requests


class ShopifyConnector(BaseConnector):
    """Connector for Shopify e-commerce platform"""

    def __init__(self, config: ConnectorConfig):
        super().__init__(config)
        self.store_url = config.additional_config.get('store_url')
        self.api_version = config.additional_config.get('api_version', '2024-01')
        self.base_url = f"https://{self.store_url}/admin/api/{self.api_version}"

    def authenticate(self) -> bool:
        """Test Shopify API credentials"""
        try:
            headers = {'X-Shopify-Access-Token': self.config.api_key}
            response = requests.get(f"{self.base_url}/shop.json", headers=headers, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Shopify auth failed: {e}")
            return False

    def fetch_customer_data(self, start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
        """Fetch customer data from Shopify"""

        headers = {'X-Shopify-Access-Token': self.config.api_key}

        # Fetch customers
        customers_url = f"{self.base_url}/customers.json"
        params = {'limit': 250}  # Max per page

        if start_date:
            params['created_at_min'] = start_date
        if end_date:
            params['created_at_max'] = end_date

        all_customers = []
        page = 1

        while page <= 10:  # Limit to 10 pages = 2500 customers (adjust as needed)
            try:
                response = requests.get(customers_url, headers=headers, params=params, timeout=30)

                if response.status_code != 200:
                    print(f"❌ Shopify API error: {response.status_code}")
                    break

                data = response.json()
                customers = data.get('customers', [])

                if not customers:
                    break

                all_customers.extend(customers)
                page += 1

                # Check for next page
                if 'Link' not in response.headers:
                    break

            except Exception as e:
                print(f"❌ Error fetching customers: {e}")
                break

        return all_customers

    def transform_to_crm_format(self, raw_data: List[Dict]) -> List[Dict[str, Any]]:
        """Transform Shopify customer data to standard CRM format"""

        crm_records = []

        for customer in raw_data:
            record = {
                'customer_id': str(customer.get('id')),
                'email': customer.get('email'),
                'first_name': customer.get('first_name'),
                'last_name': customer.get('last_name'),
                'total_spent': float(customer.get('total_spent', 0)),
                'transaction_count': customer.get('orders_count', 0),
                'last_purchase_date': customer.get('last_order_date'),
                'created_at': customer.get('created_at'),
                'tags': customer.get('tags', ''),
                'accepts_marketing': customer.get('accepts_marketing', False),

                # Calculated fields
                'avg_order_value': float(customer.get('total_spent', 0)) / max(customer.get('orders_count', 1), 1),
                'online_purchase_ratio': 1.0,  # Shopify is 100% online
                'email_engagement_score': 0.7 if customer.get('accepts_marketing') else 0.3,

                # Metadata
                'source_platform': 'shopify',
                'verified_email': customer.get('verified_email', False),
            }

            crm_records.append(record)

        return crm_records


# Example usage
if __name__ == "__main__":
    print("🛒 Shopify Connector Example\n")

    config = ConnectorConfig(
        platform="shopify",
        brand_name="Demo_Store",
        api_key="YOUR_SHOPIFY_ACCESS_TOKEN",
        additional_config={
            'store_url': 'your-store.myshopify.com',
            'api_version': '2024-01'
        }
    )

    connector = ShopifyConnector(config)

    # Test sync (will fail without real credentials)
    print("Note: Replace YOUR_SHOPIFY_ACCESS_TOKEN with real token to test")
    print("\nUsage:")
    print("  result = connector.sync()")
    print("  customers = result['data']")
