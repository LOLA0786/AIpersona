"""
Base Connector Class
All platform connectors inherit from this
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
from pydantic import BaseModel
from datetime import datetime


class ConnectorConfig(BaseModel):
    """Base configuration for connectors"""
    platform: str
    brand_name: str
    api_key: str
    api_secret: str = None
    additional_config: Dict[str, Any] = {}


class BaseConnector(ABC):
    """Base class for all data connectors"""

    def __init__(self, config: ConnectorConfig):
        self.config = config
        self.platform = config.platform
        self.brand_name = config.brand_name

    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with platform API"""
        pass

    @abstractmethod
    def fetch_customer_data(self, start_date: str = None, end_date: str = None) -> List[Dict[str, Any]]:
        """Fetch customer/user data from platform"""
        pass

    @abstractmethod
    def transform_to_crm_format(self, raw_data: List[Dict]) -> List[Dict[str, Any]]:
        """Transform platform-specific data to standard CRM format"""
        pass

    def sync(self, start_date: str = None, end_date: str = None) -> Dict[str, Any]:
        """Full sync: authenticate → fetch → transform"""

        print(f"🔄 Starting {self.platform} sync for {self.brand_name}")

        # Authenticate
        if not self.authenticate():
            return {
                'success': False,
                'error': 'Authentication failed',
                'platform': self.platform
            }

        # Fetch data
        raw_data = self.fetch_customer_data(start_date, end_date)
        print(f"✓ Fetched {len(raw_data)} records from {self.platform}")

        # Transform
        crm_data = self.transform_to_crm_format(raw_data)
        print(f"✓ Transformed to standard CRM format")

        return {
            'success': True,
            'platform': self.platform,
            'brand_name': self.brand_name,
            'records_fetched': len(raw_data),
            'records_transformed': len(crm_data),
            'data': crm_data,
            'synced_at': datetime.utcnow().isoformat() + 'Z'
        }
