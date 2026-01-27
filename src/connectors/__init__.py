"""
Data Connectors - Pre-built integrations for popular platforms
"""

from .base import BaseConnector, ConnectorConfig
from .shopify import ShopifyConnector
from .salesforce import SalesforceConnector
from .instagram import InstagramConnector

__all__ = [
    'BaseConnector',
    'ConnectorConfig',
    'ShopifyConnector',
    'SalesforceConnector',
    'InstagramConnector'
]
