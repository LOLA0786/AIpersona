"""
Salesforce Connector
Fetches contact/lead data, opportunity history, engagement metrics
"""

from .base import BaseConnector, ConnectorConfig
from typing import List, Dict, Any


class SalesforceConnector(BaseConnector):
    """Connector for Salesforce CRM"""

    def __init__(self, config: ConnectorConfig):
        super().__init__(config)
        self.instance_url = config.additional_config.get('instance_url')
        self.oauth_token = config.api_key

    def authenticate(self) -> bool:
        """Test Salesforce credentials"""
        try:
            import requests
            headers = {'Authorization': f'Bearer {self.oauth_token}'}
            response = requests.get(f"{self.instance_url}/services/data/v58.0/", headers=headers, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Salesforce auth failed: {e}")
            return False

    def fetch_customer_data(self, start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
        """Fetch contact/lead data from Salesforce"""
        import requests

        headers = {'Authorization': f'Bearer {self.oauth_token}'}

        # SOQL query to fetch contacts
        soql = """
        SELECT Id, Email, FirstName, LastName, AccountId, Account.Name,
               CreatedDate, LastActivityDate, LeadSource,
               (SELECT Amount, CloseDate, StageName FROM Opportunities)
        FROM Contact
        WHERE IsDeleted = FALSE
        LIMIT 5000
        """

        if start_date:
            soql += f" AND CreatedDate >= {start_date}"

        url = f"{self.instance_url}/services/data/v58.0/query/"
        params = {'q': soql}

        try:
            response = requests.get(url, headers=headers, params=params, timeout=30)

            if response.status_code != 200:
                print(f"❌ Salesforce API error: {response.status_code}")
                return []

            data = response.json()
            return data.get('records', [])

        except Exception as e:
            print(f"❌ Error fetching Salesforce data: {e}")
            return []

    def transform_to_crm_format(self, raw_data: List[Dict]) -> List[Dict[str, Any]]:
        """Transform Salesforce contact data to standard CRM format"""

        crm_records = []

        for contact in raw_data:
            # Calculate total opportunity value
            opportunities = contact.get('Opportunities', {}).get('records', [])
            total_value = sum(opp.get('Amount', 0) or 0 for opp in opportunities)
            opp_count = len(opportunities)

            record = {
                'customer_id': contact.get('Id'),
                'email': contact.get('Email'),
                'first_name': contact.get('FirstName'),
                'last_name': contact.get('LastName'),
                'company': contact.get('Account', {}).get('Name') if contact.get('Account') else None,
                'total_spent': total_value,
                'transaction_count': opp_count,
                'last_purchase_date': contact.get('LastActivityDate'),
                'created_at': contact.get('CreatedDate'),
                'lead_source': contact.get('LeadSource'),

                # Calculated
                'avg_order_value': total_value / max(opp_count, 1),
                'email_engagement_score': 0.6,  # Default (would need email tracking data)

                # Metadata
                'source_platform': 'salesforce'
            }

            crm_records.append(record)

        return crm_records
