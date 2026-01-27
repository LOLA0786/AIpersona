"""
Brand Data Pipeline - Integrated System
Connects CRM ingestion → Vector extraction → Digital twin creation → Market simulation

USAGE:
    from src.data_pipeline.brand_pipeline import BrandPipeline

    pipeline = BrandPipeline(brand_name="HDFC_Bank")

    # Upload CRM data
    pipeline.ingest_crm_data("crm_exports/hdfc_customers.csv")

    # Create digital twins
    twins = pipeline.create_digital_twins(blend_ratio=0.7)

    # Run market simulation with digital twins
    result = pipeline.simulate_product(
        "Credit Card: ₹0 fee, instant KYC, UPI cashback",
        max_personas=1000
    )
"""

from pathlib import Path
from typing import Dict, List, Any, Optional
import json
from datetime import datetime


class BrandPipeline:
    """End-to-end pipeline for brand-specific market simulation"""

    def __init__(self, brand_name: str, base_persona_vault: str = "vaults/production_india/personas"):
        self.brand_name = brand_name
        self.brand_vault = Path(f"vaults/brands/{brand_name}")
        self.brand_vault.mkdir(parents=True, exist_ok=True)

        self.base_persona_vault = base_persona_vault
        self.crm_data = None
        self.crm_vectors = None
        self.digital_twins = None

        print(f"\n✓ Initialized pipeline for brand: {brand_name}")
        print(f"✓ Brand vault: {self.brand_vault}")

    def ingest_crm_data(self, csv_file_path: str, customer_id_col: str = 'customer_id'):
        """
        Step 1: Ingest CRM data from CSV

        Required columns:
            - customer_id (or specify custom column name)
            - total_spent (optional but recommended)
            - transaction_count (optional)
            - last_purchase_date (optional)

        Returns:
            Dict with ingestion summary
        """
        try:
            from src.data_pipeline.crm_ingestor import CRMIngestor, BehavioralVectorExtractor
            import pandas as pd

            print(f"\n📥 STEP 1: Ingesting CRM data from {csv_file_path}")

            ingestor = CRMIngestor()

            # Load and clean
            df = ingestor.ingest_csv(csv_file_path, customer_id_col)
            df = ingestor.clean_and_normalize(df)
            self.crm_data = df

            # Extract patterns
            patterns = ingestor.extract_purchase_patterns(df)

            # Extract behavioral vectors
            extractor = BehavioralVectorExtractor()
            self.crm_vectors = extractor.extract_vectors(df)

            # Save vectors
            vectors_file = self.brand_vault / "crm_behavioral_vectors.json"
            with open(vectors_file, 'w') as f:
                json.dump({
                    'brand': self.brand_name,
                    'total_customers': len(self.crm_vectors),
                    'vectors': self.crm_vectors,
                    'patterns': patterns,
                    'ingested_at': datetime.utcnow().isoformat() + 'Z'
                }, f, indent=2)

            print(f"✓ Extracted {len(self.crm_vectors)} behavioral vectors")
            print(f"✓ Saved to {vectors_file}")

            return {
                'success': True,
                'total_customers': len(self.crm_vectors),
                'patterns': patterns
            }

        except ImportError:
            return {
                'success': False,
                'error': 'pandas not installed. Run: pip install pandas numpy'
            }

    def create_digital_twins(self, blend_ratio: float = 0.7, max_twins: Optional[int] = None):
        """
        Step 2: Create digital twins by blending CRM data with synthetic personas

        Args:
            blend_ratio: 0-1, weight of CRM data vs synthetic (0.7 = 70% CRM, 30% synthetic)
            max_twins: Optional limit on number of twins to create

        Returns:
            List of digital twin personas
        """
        from src.data_pipeline.digital_twin_updater import DigitalTwinUpdater

        if not self.crm_vectors:
            raise ValueError("Must call ingest_crm_data() first")

        print(f"\n🔄 STEP 2: Creating digital twins (blend ratio: {blend_ratio*100:.0f}% CRM)")

        updater = DigitalTwinUpdater(self.base_persona_vault)

        # Limit twins if specified
        vectors_to_use = self.crm_vectors[:max_twins] if max_twins else self.crm_vectors

        # Create twins
        self.digital_twins = updater.create_digital_twins(vectors_to_use, blend_ratio)

        # Save twins
        twin_vault = self.brand_vault / "digital_twins"
        updater.save_digital_twins(self.digital_twins, str(twin_vault))

        print(f"✓ Created {len(self.digital_twins)} digital twins")
        print(f"✓ Saved to {twin_vault}")

        return self.digital_twins

    def simulate_product(
        self,
        product_description: str,
        max_personas: int = 500,
        use_digital_twins: bool = True
    ) -> Dict[str, Any]:
        """
        Step 3: Run market simulation using digital twins

        Args:
            product_description: Product to test
            max_personas: Number of personas to simulate
            use_digital_twins: Use brand's digital twins vs generic personas

        Returns:
            Simulation results with adoption probability and segments
        """
        from src.simulator.market_simulator_v4_banking import BankingSimulatorV4

        print(f"\n🎯 STEP 3: Running market simulation")
        print(f"Product: {product_description}")

        if use_digital_twins and self.digital_twins:
            # Use brand-specific digital twins
            twin_vault = self.brand_vault / "digital_twins"
            print(f"✓ Using {len(self.digital_twins)} brand-specific digital twins")
            sim = BankingSimulatorV4(str(twin_vault))
        else:
            # Use generic personas
            print(f"✓ Using generic synthetic personas")
            sim = BankingSimulatorV4(self.base_persona_vault)

        result = sim.run(product_description, max_personas=max_personas)

        # Save result
        result_file = self.brand_vault / f"simulation_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        with open(result_file, 'w') as f:
            json.dump(result, f, indent=2)

        print(f"\n✅ Simulation complete:")
        print(f"  Adoption: {result['result']['adoption_probability']*100:.1f}%")
        print(f"  Saved to {result_file}")

        return result

    def update_twins_from_new_data(self, new_csv_file: str, update_rate: float = 0.3):
        """
        Step 4: Update existing digital twins with new CRM data

        Args:
            new_csv_file: Path to new CRM export
            update_rate: How much to adjust twins (0.3 = move 30% toward new data)

        Returns:
            Updated twins
        """
        from src.data_pipeline.crm_ingestor import CRMIngestor, BehavioralVectorExtractor
        from src.data_pipeline.digital_twin_updater import DigitalTwinUpdater
        import pandas as pd

        print(f"\n🔄 STEP 4: Updating digital twins with new data")

        # Ingest new data
        ingestor = CRMIngestor()
        df = ingestor.ingest_csv(new_csv_file)
        df = ingestor.clean_and_normalize(df)

        # Extract new vectors
        extractor = BehavioralVectorExtractor()
        new_vectors = extractor.extract_vectors(df)

        # Update twins
        updater = DigitalTwinUpdater(self.base_persona_vault)
        twin_vault = self.brand_vault / "digital_twins"

        updated_twins = updater.update_existing_twins(
            new_vectors,
            str(twin_vault),
            update_rate
        )

        print(f"✓ Updated {len(updated_twins)} digital twins")
        return updated_twins

    def get_brand_summary(self) -> Dict[str, Any]:
        """Get summary of brand's digital twin ecosystem"""
        from src.data_pipeline.digital_twin_updater import DigitalTwinUpdater

        twin_vault = self.brand_vault / "digital_twins"

        if not twin_vault.exists():
            return {'error': 'No digital twins created yet'}

        updater = DigitalTwinUpdater(self.base_persona_vault)
        summary = updater.get_brand_digital_twin_summary(str(twin_vault))

        summary['brand_name'] = self.brand_name
        summary['vault_path'] = str(twin_vault)

        return summary


if __name__ == "__main__":
    print("\n" + "="*80)
    print("BRAND DATA PIPELINE - INTEGRATED TEST")
    print("="*80)

    # Simulate end-to-end flow
    print("\n📋 Simulating brand pipeline for 'Demo_Brand'...\n")

    pipeline = BrandPipeline(brand_name="Demo_Brand")

    # Simulate CRM data (in production, this would be: pipeline.ingest_crm_data("hdfc_customers.csv"))
    print("(Skipping CRM ingestion - would require pandas)")
    print("(In production: pipeline.ingest_crm_data('crm_export.csv'))")

    # Simulate vector creation
    print("\n📊 Creating sample behavioral vectors...")
    import random
    sample_vectors = []
    for i in range(20):
        sample_vectors.append({
            'customer_id': f'CUST{i:05d}',
            'dna_traits': {
                'price_sensitivity': random.randint(60, 90),
                'brand_loyalty': random.randint(70, 95),
                'trust_bias': random.randint(50, 80),
                'skepticism_index': random.randint(30, 60),
                'convenience_drive': random.randint(70, 95),
                'status_drive': random.randint(50, 85),
                'switching_likelihood': random.randint(20, 60),
                'ad_susceptibility': random.randint(50, 80)
            }
        })

    pipeline.crm_vectors = sample_vectors

    # Create digital twins
    twins = pipeline.create_digital_twins(blend_ratio=0.7, max_twins=20)

    # Run simulation
    result = pipeline.simulate_product(
        "HDFC Credit Card: ₹0 fee, instant KYC, existing customers",
        max_personas=20,
        use_digital_twins=True
    )

    # Get summary
    summary = pipeline.get_brand_summary()
    print(f"\n📈 Brand Summary:")
    print(f"  Total Digital Twins: {summary.get('total_twins', 0)}")

    print("\n✅ INTEGRATED PIPELINE TEST COMPLETE")
    print("\nProduction Usage:")
    print("  1. pipeline.ingest_crm_data('customers.csv')")
    print("  2. pipeline.create_digital_twins(blend_ratio=0.7)")
    print("  3. pipeline.simulate_product('Your product here')")
    print("  4. pipeline.update_twins_from_new_data('new_customers.csv')")
