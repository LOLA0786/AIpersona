"""
Instagram Connector
Fetches follower data, engagement metrics, audience insights
"""

from .base import BaseConnector, ConnectorConfig
from typing import List, Dict, Any


class InstagramConnector(BaseConnector):
    """Connector for Instagram Business API"""

    def __init__(self, config: ConnectorConfig):
        super().__init__(config)
        self.access_token = config.api_key
        self.instagram_account_id = config.additional_config.get('instagram_account_id')

    def authenticate(self) -> bool:
        """Test Instagram API credentials"""
        try:
            import requests
            url = f"https://graph.facebook.com/v18.0/{self.instagram_account_id}"
            params = {'fields': 'username', 'access_token': self.access_token}
            response = requests.get(url, params=params, timeout=10)
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Instagram auth failed: {e}")
            return False

    def fetch_customer_data(self, start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
        """Fetch audience insights from Instagram"""
        import requests

        # Fetch audience insights
        url = f"https://graph.facebook.com/v18.0/{self.instagram_account_id}/insights"
        params = {
            'metric': 'audience_city,audience_country,audience_gender_age,follower_count',
            'period': 'lifetime',
            'access_token': self.access_token
        }

        try:
            response = requests.get(url, params=params, timeout=30)

            if response.status_code != 200:
                print(f"❌ Instagram API error: {response.status_code}")
                return []

            data = response.json()
            return data.get('data', [])

        except Exception as e:
            print(f"❌ Error fetching Instagram data: {e}")
            return []

    def transform_to_crm_format(self, raw_data: List[Dict]) -> List[Dict[str, Any]]:
        """
        Transform Instagram audience data to CRM format
        Note: Instagram doesn't provide individual user data, only aggregates
        """

        # For now, return aggregate insights
        # In production, would segment synthetic personas based on these insights

        return [{
            'platform': 'instagram',
            'data_type': 'audience_insights',
            'insights': raw_data,
            'note': 'Instagram provides aggregate data only. Use for persona segmentation.'
        }]
