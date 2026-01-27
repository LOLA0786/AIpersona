"""
Digital Twin Updater
Blends CRM behavioral vectors with synthetic personas
Creates living digital twins that update in real-time
"""

import json
import random
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime


class DigitalTwinUpdater:
    """Updates synthetic personas with real CRM data to create digital twins"""

    def __init__(self, persona_vault_dir: str):
        self.persona_vault_dir = Path(persona_vault_dir)
        self.personas = self._load_personas()
        print(f"✓ Loaded {len(self.personas)} base personas")

    def _load_personas(self) -> List[Dict[str, Any]]:
        """Load synthetic personas from vault"""
        personas = []
        for pattern in ["IN-PER-*.json", "AE-PER-*.json", "AF-*.json"]:
            for f in self.persona_vault_dir.glob(pattern):
                try:
                    personas.append(json.loads(f.read_text()))
                except Exception:
                    continue
        return personas

    def create_digital_twins(
        self,
        crm_vectors: List[Dict[str, Any]],
        blend_ratio: float = 0.7
    ) -> List[Dict[str, Any]]:
        """
        Create digital twins by blending CRM data with synthetic personas

        Args:
            crm_vectors: Behavioral vectors from CRM data
            blend_ratio: 0-1, how much to weight CRM data vs synthetic (0.7 = 70% CRM, 30% synthetic)

        Returns:
            List of digital twin personas
        """

        digital_twins = []

        print(f"\n🔄 Creating digital twins (blend ratio: {blend_ratio*100:.0f}% CRM / {(1-blend_ratio)*100:.0f}% synthetic)")

        # Match CRM customers to synthetic personas
        for i, crm_vector in enumerate(crm_vectors):
            # Select a random synthetic persona as base
            base_persona = random.choice(self.personas).copy()

            # Create digital twin
            twin = self._blend_persona_with_crm(base_persona, crm_vector, blend_ratio)
            twin['digital_twin_metadata'] = {
                'created_at': datetime.utcnow().isoformat() + 'Z',
                'source': 'crm_blend',
                'crm_customer_id': crm_vector.get('customer_id'),
                'base_persona_id': base_persona.get('persona_id'),
                'blend_ratio': blend_ratio,
                'is_digital_twin': True
            }

            digital_twins.append(twin)

        print(f"✓ Created {len(digital_twins)} digital twins")
        return digital_twins

    def _blend_persona_with_crm(
        self,
        base_persona: Dict[str, Any],
        crm_vector: Dict[str, Any],
        blend_ratio: float
    ) -> Dict[str, Any]:
        """Blend a synthetic persona with CRM behavioral vector"""

        twin = base_persona.copy()

        # Update DNA traits by blending
        crm_dna = crm_vector.get('dna_traits', {})
        persona_dna = base_persona.get('persona_dna', {}).get('dimensions', {})

        blended_dna = {}
        for trait in ['price_sensitivity', 'brand_loyalty', 'trust_bias', 'skepticism_index',
                      'convenience_drive', 'status_drive', 'switching_likelihood', 'ad_susceptibility']:

            crm_value = crm_dna.get(trait, persona_dna.get(trait, 50))
            persona_value = persona_dna.get(trait, 50)

            # Blend: weighted average
            blended_value = int(blend_ratio * crm_value + (1 - blend_ratio) * persona_value)
            blended_dna[trait] = max(0, min(100, blended_value))

        # Update persona DNA
        if 'persona_dna' not in twin:
            twin['persona_dna'] = {'dimensions': {}}
        twin['persona_dna']['dimensions'] = blended_dna

        # Mark as updated
        twin['updated_at'] = datetime.utcnow().isoformat() + 'Z'

        return twin

    def save_digital_twins(self, digital_twins: List[Dict[str, Any]], output_dir: str):
        """Save digital twins to vault"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        for twin in digital_twins:
            twin_id = twin['digital_twin_metadata']['crm_customer_id']
            filename = output_path / f"TWIN-{twin_id}.json"

            with open(filename, 'w') as f:
                json.dump(twin, f, indent=2, ensure_ascii=False)

        print(f"✓ Saved {len(digital_twins)} digital twins to {output_dir}")

    def update_existing_twins(
        self,
        new_crm_data: List[Dict[str, Any]],
        twin_vault_dir: str,
        update_rate: float = 0.3
    ) -> List[Dict[str, Any]]:
        """
        Update existing digital twins with new CRM data

        Args:
            new_crm_data: New behavioral vectors from CRM
            twin_vault_dir: Directory containing existing twins
            update_rate: How much to adjust twins (0.3 = 30% toward new data)

        Returns:
            Updated digital twins
        """

        twin_vault = Path(twin_vault_dir)
        updated_twins = []

        print(f"\n🔄 Updating existing digital twins (update rate: {update_rate*100:.0f}%)")

        for crm_vector in new_crm_data:
            customer_id = crm_vector.get('customer_id')
            twin_file = twin_vault / f"TWIN-{customer_id}.json"

            if twin_file.exists():
                # Load existing twin
                twin = json.loads(twin_file.read_text())

                # Update DNA traits incrementally
                current_dna = twin.get('persona_dna', {}).get('dimensions', {})
                new_dna = crm_vector.get('dna_traits', {})

                for trait, new_value in new_dna.items():
                    current_value = current_dna.get(trait, 50)
                    # Move current value toward new value
                    updated_value = int(current_value + update_rate * (new_value - current_value))
                    current_dna[trait] = max(0, min(100, updated_value))

                twin['persona_dna']['dimensions'] = current_dna
                twin['updated_at'] = datetime.utcnow().isoformat() + 'Z'
                twin['digital_twin_metadata']['last_crm_update'] = datetime.utcnow().isoformat() + 'Z'

                # Save updated twin
                with open(twin_file, 'w') as f:
                    json.dump(twin, f, indent=2, ensure_ascii=False)

                updated_twins.append(twin)

        print(f"✓ Updated {len(updated_twins)} digital twins")
        return updated_twins

    def get_brand_digital_twin_summary(self, twin_vault_dir: str) -> Dict[str, Any]:
        """Get aggregate summary of all digital twins for a brand"""

        twin_vault = Path(twin_vault_dir)
        twins = []

        for f in twin_vault.glob("TWIN-*.json"):
            try:
                twins.append(json.loads(f.read_text()))
            except Exception:
                continue

        if not twins:
            return {'total_twins': 0}

        # Aggregate DNA traits
        trait_aggregates = {}
        for trait in ['price_sensitivity', 'brand_loyalty', 'trust_bias', 'skepticism_index',
                      'convenience_drive', 'status_drive', 'switching_likelihood', 'ad_susceptibility']:

            values = []
            for twin in twins:
                dna = twin.get('persona_dna', {}).get('dimensions', {})
                if trait in dna:
                    values.append(dna[trait])

            if values:
                trait_aggregates[trait] = {
                    'mean': sum(values) / len(values),
                    'min': min(values),
                    'max': max(values),
                    'range': max(values) - min(values)
                }

        return {
            'total_twins': len(twins),
            'trait_aggregates': trait_aggregates,
            'created_at': twins[0].get('digital_twin_metadata', {}).get('created_at') if twins else None,
            'last_updated': max([t.get('updated_at', '') for t in twins])
        }


if __name__ == "__main__":
    print("\n" + "="*80)
    print("DIGITAL TWIN UPDATER TEST")
    print("="*80 + "\n")

    # Simulate CRM vectors
    sample_crm_vectors = []
    for i in range(10):
        vector = {
            'customer_id': f'CUST{i:05d}',
            'dna_traits': {
                'price_sensitivity': random.randint(50, 90),
                'brand_loyalty': random.randint(60, 95),
                'trust_bias': random.randint(40, 80),
                'skepticism_index': random.randint(30, 70),
                'convenience_drive': random.randint(60, 95),
                'status_drive': random.randint(40, 80),
                'switching_likelihood': random.randint(30, 70),
                'ad_susceptibility': random.randint(40, 75)
            }
        }
        sample_crm_vectors.append(vector)

    print(f"✓ Generated {len(sample_crm_vectors)} sample CRM vectors")

    # Test digital twin creation
    try:
        updater = DigitalTwinUpdater("vaults/production_india/personas")

        # Create digital twins
        twins = updater.create_digital_twins(sample_crm_vectors, blend_ratio=0.7)

        print(f"\nSample Digital Twin DNA:")
        twin_dna = twins[0].get('persona_dna', {}).get('dimensions', {})
        for trait, value in twin_dna.items():
            print(f"  {trait}: {value}")

        print(f"\nMetadata:")
        metadata = twins[0].get('digital_twin_metadata', {})
        for key, value in metadata.items():
            print(f"  {key}: {value}")

        # Save twins
        updater.save_digital_twins(twins, "vaults/digital_twins_test")

        print("\n✅ Digital Twin System Test Complete")

    except Exception as e:
        print(f"(Skipping test: {e})")
