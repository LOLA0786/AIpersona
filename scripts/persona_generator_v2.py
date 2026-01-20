#!/usr/bin/env python3
import argparse
from scripts.privatevault_layer import VaultManager
from scripts.persona_generator import PersonaGenerator

class SecurePersonaGenerator:
    def __init__(self, vault_id, encryption_enabled=True, compliance_mode="standard", seed=None):
        self.vault = VaultManager(vault_id=vault_id, encryption_enabled=encryption_enabled, compliance_mode=compliance_mode)
        self.base = PersonaGenerator(seed=seed)
        print("✓ Secure Persona Generator initialized")

    def generate_batch(self, count):
        personas=[]
        for i in range(1, count+1):
            p = self.base.generate_one_persona(i)
            self.vault.store_persona(p, p["persona_id"])
            personas.append(p)
        return personas

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=100)
    ap.add_argument("--vault-id", default="client_default")
    ap.add_argument("--encryption", default="true")
    ap.add_argument("--compliance", default="standard", choices=["standard","RBI","HIPAA","SOC2"])
    ap.add_argument("--seed", type=int, default=None)
    args=ap.parse_args()

    gen = SecurePersonaGenerator(
        vault_id=args.vault_id,
        encryption_enabled=args.encryption.lower()=="true",
        compliance_mode=args.compliance,
        seed=args.seed
    )
    gen.generate_batch(args.count)
    print("✅ Personas generated + stored in vault")

if __name__=="__main__":
    main()
