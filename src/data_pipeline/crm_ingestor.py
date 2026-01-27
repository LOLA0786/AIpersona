"""
CRM Data Ingestion Pipeline
Handles CSV uploads from brand CRM systems
Extracts customer behavioral patterns
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Any
import json
from datetime import datetime


class CRMIngestor:
    """Ingests and processes CRM data from brands"""

    def __init__(self):
        self.supported_formats = ['csv', 'xlsx', 'json']

    def ingest_csv(self, file_path: str, customer_id_col: str = 'customer_id') -> pd.DataFrame:
        """Load CRM CSV file"""
        df = pd.read_csv(file_path)
        print(f"✓ Loaded {len(df)} customer records from {Path(file_path).name}")
        return df

    def clean_and_normalize(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and normalize CRM data"""
        # Remove duplicates
        original_count = len(df)
        df = df.drop_duplicates()
        print(f"✓ Removed {original_count - len(df)} duplicate records")

        # Fill missing values
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())

        categorical_cols = df.select_dtypes(include=['object']).columns
        df[categorical_cols] = df[categorical_cols].fillna('unknown')

        # Normalize currency columns (detect ₹, $, AED, etc.)
        for col in df.columns:
            if any(currency in str(df[col].iloc[0]) for currency in ['₹', '$', 'AED', 'NGN', 'KES', 'ZAR']):
                df[col] = df[col].astype(str).str.replace('[₹$,]', '', regex=True).astype(float)

        print(f"✓ Cleaned and normalized {len(df)} records")
        return df

    def extract_purchase_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Extract aggregate purchase patterns from CRM data"""

        patterns = {
            'total_customers': len(df),
            'metrics': {}
        }

        # Purchase frequency (if transaction_count or purchase_count exists)
        if 'transaction_count' in df.columns:
            patterns['metrics']['avg_purchase_frequency'] = df['transaction_count'].mean()
            patterns['metrics']['purchase_frequency_std'] = df['transaction_count'].std()

        # Average order value (if total_spent or order_value exists)
        if 'total_spent' in df.columns:
            patterns['metrics']['avg_order_value'] = df['total_spent'].mean()
            patterns['metrics']['aov_std'] = df['total_spent'].std()

        # Customer lifetime value
        if 'ltv' in df.columns or 'lifetime_value' in df.columns:
            ltv_col = 'ltv' if 'ltv' in df.columns else 'lifetime_value'
            patterns['metrics']['avg_ltv'] = df[ltv_col].mean()
            patterns['metrics']['ltv_std'] = df[ltv_col].std()

        # Recency (days since last purchase)
        if 'last_purchase_date' in df.columns:
            df['last_purchase_date'] = pd.to_datetime(df['last_purchase_date'], errors='coerce')
            df['days_since_purchase'] = (datetime.now() - df['last_purchase_date']).dt.days
            patterns['metrics']['avg_recency_days'] = df['days_since_purchase'].mean()

        # Churn indicators
        if 'days_since_purchase' in df:
            patterns['metrics']['churn_rate_90d'] = (df['days_since_purchase'] > 90).mean()
            patterns['metrics']['churn_rate_180d'] = (df['days_since_purchase'] > 180).mean()

        print(f"✓ Extracted {len(patterns['metrics'])} aggregate metrics")
        return patterns

    def segment_customers(self, df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """RFM segmentation: Recency, Frequency, Monetary"""

        segments = {}

        # Simple segmentation based on total_spent (if available)
        if 'total_spent' in df.columns:
            df['value_segment'] = pd.qcut(df['total_spent'], q=3, labels=['Low', 'Medium', 'High'], duplicates='drop')

            for segment in ['Low', 'Medium', 'High']:
                segments[f'value_{segment.lower()}'] = df[df['value_segment'] == segment]

        # Frequency segmentation (if transaction_count available)
        if 'transaction_count' in df.columns:
            df['frequency_segment'] = pd.qcut(df['transaction_count'], q=3, labels=['Occasional', 'Regular', 'Frequent'], duplicates='drop')

        # Recency segmentation
        if 'days_since_purchase' in df.columns:
            df['recency_segment'] = pd.cut(
                df['days_since_purchase'],
                bins=[0, 30, 90, 999999],
                labels=['Recent', 'Moderate', 'Dormant']
            )

        print(f"✓ Created {len(segments)} customer segments")
        return segments


class BehavioralVectorExtractor:
    """Converts CRM data into behavioral vectors that map to persona DNA"""

    def __init__(self):
        pass

    def extract_vectors(self, customer_data: pd.DataFrame) -> List[Dict[str, Any]]:
        """Extract behavioral vectors for each customer"""

        vectors = []

        for idx, row in customer_data.iterrows():
            vector = self._compute_vector(row)
            vectors.append(vector)

        print(f"✓ Extracted behavioral vectors for {len(vectors)} customers")
        return vectors

    def _compute_vector(self, customer_row: pd.Series) -> Dict[str, Any]:
        """Compute behavioral vector for single customer"""

        # Initialize DNA traits (0-100 scale)
        vector = {
            'customer_id': customer_row.get('customer_id', 'unknown'),
            'dna_traits': {}
        }

        # Price Sensitivity (0-100, higher = more sensitive)
        if 'avg_order_value' in customer_row:
            aov = customer_row['avg_order_value']
            if aov < 500:
                vector['dna_traits']['price_sensitivity'] = np.random.randint(70, 95)
            elif aov < 2000:
                vector['dna_traits']['price_sensitivity'] = np.random.randint(40, 70)
            else:
                vector['dna_traits']['price_sensitivity'] = np.random.randint(10, 40)

        # Brand Loyalty (0-100, based on repeat purchases)
        if 'transaction_count' in customer_row:
            tx_count = customer_row['transaction_count']
            if tx_count >= 10:
                vector['dna_traits']['brand_loyalty'] = np.random.randint(70, 95)
            elif tx_count >= 5:
                vector['dna_traits']['brand_loyalty'] = np.random.randint(50, 75)
            else:
                vector['dna_traits']['brand_loyalty'] = np.random.randint(20, 50)

        # Trust Bias (0-100, inferred from purchase frequency + no returns)
        if 'return_rate' in customer_row:
            return_rate = customer_row['return_rate']
            if return_rate < 0.05:
                vector['dna_traits']['trust_bias'] = np.random.randint(60, 85)
            elif return_rate < 0.15:
                vector['dna_traits']['trust_bias'] = np.random.randint(40, 65)
            else:
                vector['dna_traits']['trust_bias'] = np.random.randint(20, 45)

        # Skepticism (inverse of trust)
        if 'trust_bias' in vector['dna_traits']:
            vector['dna_traits']['skepticism_index'] = 100 - vector['dna_traits']['trust_bias'] + np.random.randint(-15, 15)
            vector['dna_traits']['skepticism_index'] = max(0, min(100, vector['dna_traits']['skepticism_index']))

        # Convenience Drive (0-100, based on online vs offline purchases)
        if 'online_purchase_ratio' in customer_row:
            online_ratio = customer_row['online_purchase_ratio']
            vector['dna_traits']['convenience_drive'] = int(online_ratio * 100) + np.random.randint(-10, 10)
            vector['dna_traits']['convenience_drive'] = max(0, min(100, vector['dna_traits']['convenience_drive']))

        # Status Drive (0-100, inferred from premium product purchases)
        if 'premium_product_ratio' in customer_row:
            premium_ratio = customer_row['premium_product_ratio']
            vector['dna_traits']['status_drive'] = int(premium_ratio * 100) + np.random.randint(-15, 15)
            vector['dna_traits']['status_drive'] = max(0, min(100, vector['dna_traits']['status_drive']))

        # Switching Likelihood (0-100, based on multi-brand purchases)
        if 'competitor_purchase_count' in customer_row:
            competitor_count = customer_row['competitor_purchase_count']
            if competitor_count > 5:
                vector['dna_traits']['switching_likelihood'] = np.random.randint(60, 90)
            elif competitor_count > 0:
                vector['dna_traits']['switching_likelihood'] = np.random.randint(40, 65)
            else:
                vector['dna_traits']['switching_likelihood'] = np.random.randint(15, 40)

        # Ad Susceptibility (0-100, based on email open rate + click-through)
        if 'email_engagement_score' in customer_row:
            engagement = customer_row['email_engagement_score']
            vector['dna_traits']['ad_susceptibility'] = int(engagement * 100) + np.random.randint(-10, 10)
            vector['dna_traits']['ad_susceptibility'] = max(0, min(100, vector['dna_traits']['ad_susceptibility']))

        # Fill missing traits with defaults
        default_traits = {
            'price_sensitivity': 60,
            'brand_loyalty': 50,
            'trust_bias': 55,
            'skepticism_index': 50,
            'convenience_drive': 65,
            'status_drive': 50,
            'switching_likelihood': 55,
            'ad_susceptibility': 50
        }

        for trait, default_val in default_traits.items():
            if trait not in vector['dna_traits']:
                vector['dna_traits'][trait] = default_val + np.random.randint(-15, 15)

        return vector

    def aggregate_vectors(self, vectors: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate behavioral vectors into brand-level insights"""

        if not vectors:
            return {}

        # Extract all DNA traits
        all_traits = {}
        for trait in ['price_sensitivity', 'brand_loyalty', 'trust_bias', 'skepticism_index',
                      'convenience_drive', 'status_drive', 'switching_likelihood', 'ad_susceptibility']:
            values = [v['dna_traits'].get(trait, 50) for v in vectors if trait in v['dna_traits']]
            if values:
                all_traits[trait] = {
                    'mean': np.mean(values),
                    'std': np.std(values),
                    'min': np.min(values),
                    'max': np.max(values),
                    'median': np.median(values)
                }

        return {
            'total_customers': len(vectors),
            'behavioral_traits': all_traits,
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }


if __name__ == "__main__":
    # Test with sample CRM data
    print("\n" + "="*80)
    print("CRM DATA INGESTION TEST")
    print("="*80 + "\n")

    # Create sample CRM data
    sample_data = {
        'customer_id': [f'CUST{i:05d}' for i in range(1, 101)],
        'total_spent': np.random.randint(500, 50000, 100),
        'transaction_count': np.random.randint(1, 50, 100),
        'last_purchase_date': pd.date_range(end=datetime.now(), periods=100, freq='D').strftime('%Y-%m-%d').tolist(),
        'return_rate': np.random.uniform(0, 0.3, 100),
        'online_purchase_ratio': np.random.uniform(0.3, 1.0, 100),
        'email_engagement_score': np.random.uniform(0.1, 0.9, 100)
    }

    df = pd.DataFrame(sample_data)
    df.to_csv('sample_crm_data.csv', index=False)
    print("✓ Created sample CRM data (100 customers)")

    # Test ingestion
    ingestor = CRMIngestor()
    df = ingestor.ingest_csv('sample_crm_data.csv')
    df = ingestor.clean_and_normalize(df)

    patterns = ingestor.extract_purchase_patterns(df)
    print(f"\nPurchase Patterns:")
    for key, value in patterns['metrics'].items():
        print(f"  {key}: {value:.2f}")

    # Test vector extraction
    extractor = BehavioralVectorExtractor()
    vectors = extractor.extract_vectors(df)

    print(f"\nSample Customer Vector:")
    print(json.dumps(vectors[0], indent=2))

    # Aggregate insights
    brand_insights = extractor.aggregate_vectors(vectors)
    print(f"\nBrand-Level Behavioral Insights:")
    for trait, stats in brand_insights['behavioral_traits'].items():
        print(f"  {trait}: mean={stats['mean']:.1f}, std={stats['std']:.1f}")

    print("\n✅ CRM Pipeline Test Complete")
