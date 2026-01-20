#!/usr/bin/env python3
import hashlib
import uuid, json, time, secrets
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from cryptography.fernet import Fernet

class VaultEncryption:
    def __init__(self, vault_id: str, master_key: Optional[bytes] = None):
        self.vault_id = vault_id
        self.master_key = master_key or Fernet.generate_key()
        self.cipher = Fernet(self.master_key)

    def encrypt_data(self, data: Dict) -> str:
        b = json.dumps(data).encode("utf-8")
        return self.cipher.encrypt(b).decode("utf-8")

    def decrypt_data(self, encrypted_str: str) -> Dict:
        b = encrypted_str.encode("utf-8")
        out = self.cipher.decrypt(b)
        return json.loads(out.decode("utf-8"))

    def _get_nested(self, data: Dict, path: str):
        cur = data
        for k in path.split("."):
            if isinstance(cur, dict) and k in cur:
                cur = cur[k]
            else:
                return None
        return cur

    def _set_nested(self, data: Dict, path: str, value):
        keys = path.split(".")
        cur = data
        for k in keys[:-1]:
            if k not in cur:
                cur[k] = {}
            cur = cur[k]
        cur[keys[-1]] = value

    def encrypt_persona(self, persona: Dict) -> Dict:
        encrypted = json.loads(json.dumps(persona))
        sensitive = [
            "identity.name",
            "identity.demographics.age",
            "identity.geo.city",
            "identity.income",
            "behavior.payments",
            "voice.sample_phrases",
        ]
        for fp in sensitive:
            v = self._get_nested(persona, fp)
            if v is not None:
                self._set_nested(encrypted, fp, self.encrypt_data({"value": v}))
        encrypted["_encryption"] = {
            "encrypted": True,
            "vault_id": self.vault_id,
            "timestamp": datetime.utcnow().isoformat()+"Z",
            "fields_encrypted": sensitive
        }
        return encrypted

    def decrypt_persona(self, encrypted_persona: Dict) -> Dict:
        if not encrypted_persona.get("_encryption", {}).get("encrypted"):
            return encrypted_persona
        dec = json.loads(json.dumps(encrypted_persona))
        for fp in encrypted_persona["_encryption"]["fields_encrypted"]:
            ev = self._get_nested(encrypted_persona, fp)
            if isinstance(ev, str):
                dv = self.decrypt_data(ev)
                self._set_nested(dec, fp, dv["value"])
        dec.pop("_encryption", None)
        return dec

class WORMAuditLog:
    @staticmethod
    def _canonical_json(obj) -> str:
        import json
        return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    @classmethod
    def _hash_event(cls, event: dict) -> str:
        import hashlib
        event_copy = dict(event)
        event_copy.pop("hash", None)
        payload = cls._canonical_json(event_copy)
        return hashlib.sha256(payload.encode()).hexdigest()

    def __init__(self, vault_id: str, log_dir: str = "vault_audit/"):
        self.vault_id = vault_id
        self.log_dir = Path(log_dir) / vault_id
        self.chain_id = str(uuid.uuid4())
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_log_file = self.log_dir / f"audit_{datetime.utcnow().strftime('%Y%m%d')}.jsonl"
        self.merkle_tree = []

    def append(self, event: Dict) -> str:
        """Append event to WORM log and return hash"""
        event = dict(event)  # copy caller input

        # Add timestamp and sequence
        event["timestamp"] = datetime.utcnow().isoformat() + "Z"
        event["vault_id"] = self.vault_id
        event["chain_id"] = self.chain_id
        event["sequence"] = len(self.merkle_tree)

        # Add previous hash for chain integrity
        event["prev_hash"] = self.merkle_tree[-1] if self.merkle_tree else "0" * 64

        # Calculate hash over event EXCLUDING hash itself (canonical)
        event["hash"] = self._hash_event(event)

        # Append to log file
        with open(self.current_log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(event, separators=(",", ":")) + "\n")

        self.merkle_tree.append(event["hash"])
        return event["hash"]

    def verify_integrity(self) -> bool:
        """Verify audit log hasn\x27t been tampered with"""
        if not self.current_log_file.exists():
            return True

        events = []
        with open(self.current_log_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                events.append(json.loads(line))

        for i, ev in enumerate(events):
            stored_hash = ev.get("hash")
            if not stored_hash:
                return False

            payload = dict(ev)
            payload.pop("hash", None)
            payload_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
            calc_hash = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()

            if stored_hash != calc_hash:
                return False

            if i == 0:
                if ev.get("prev_hash") != "0" * 64:
                    return False
            else:
                if ev.get("prev_hash") != events[i-1].get("hash"):
                    return False

        return True
        events = []
        with open(self.current_log_file, "r") as f:
            for line in f:
                events.append(json.loads(line))

        for i, ev in enumerate(events):
            ev_copy = ev.copy()
            stored_hash = ev_copy.pop("hash")
            ev_json = json.dumps(ev_copy, sort_keys=True)
            calc_hash = hashlib.sha256(ev_json.encode()).hexdigest()
            if stored_hash != calc_hash:
                return False
            if i > 0 and ev["prev_hash"] != events[i-1]["hash"]:
                return False
        return True

    def get_events(self) -> List[Dict]:
        if not self.current_log_file.exists():
            return []
        out = []
        with open(self.current_log_file, "r") as f:
            for line in f:
                out.append(json.loads(line))
        return out

class VaultManager:
    def __init__(self, vault_id: str, base_dir: str = "vaults/", encryption_enabled: bool = True, compliance_mode: str = "standard"):
        self.vault_id = vault_id
        self.base_dir = Path(base_dir)
        self.vault_dir = self.base_dir / vault_id
        self.vault_dir.mkdir(parents=True, exist_ok=True)

        self.encryption_enabled = encryption_enabled
        self.key_file = self.vault_dir / "vault_key.key"
        if encryption_enabled:
            if self.key_file.exists():
                master_key = self.key_file.read_bytes()
            else:
                master_key = None
            self.encryption = VaultEncryption(vault_id, master_key=master_key)
            if master_key is None:
                self.key_file.write_bytes(self.encryption.master_key)
        else:
            self.encryption = None

        self.audit = WORMAuditLog(vault_id)

        self.compliance_mode = compliance_mode
        self.metadata = self._load_metadata()

        self.audit.append({"event":"vault_initialized","encryption_enabled": encryption_enabled,"compliance_mode": compliance_mode})

    def _meta_file(self):
        return self.vault_dir / "metadata.json"

    def _load_metadata(self):
        mf = self._meta_file()
        if mf.exists():
            return json.loads(mf.read_text())
        md = {"vault_id": self.vault_id, "created_at": datetime.utcnow().isoformat()+"Z", "personas_count": 0, "markets_count": 0, "compliance_mode": self.compliance_mode}
        self._save_metadata(md)
        return md

    def _save_metadata(self, md):
        self._meta_file().write_text(json.dumps(md, indent=2))

    def store_persona(self, persona: Dict, persona_id: str) -> str:
        stored = self.encryption.encrypt_persona(persona) if self.encryption_enabled else persona
        pfile = self.vault_dir / "personas" / f"{persona_id}.json"
        pfile.parent.mkdir(exist_ok=True)
        pfile.write_text(json.dumps(stored, indent=2))
        self.metadata["personas_count"] += 1
        self._save_metadata(self.metadata)
        self.audit.append({"event":"persona_stored","persona_id": persona_id,"encrypted": self.encryption_enabled})
        return persona_id

    def retrieve_persona(self, persona_id: str) -> Optional[Dict]:
        pfile = self.vault_dir / "personas" / f"{persona_id}.json"
        if not pfile.exists():
            return None
        stored = json.loads(pfile.read_text())
        persona = self.encryption.decrypt_persona(stored) if (self.encryption_enabled and stored.get("_encryption",{}).get("encrypted")) else stored
        self.audit.append({"event":"persona_retrieved","persona_id": persona_id})
        return persona

    def store_market_result(self, market_result: Dict, market_id: str) -> str:
        mfile = self.vault_dir / "markets" / f"{market_id}.json"
        mfile.parent.mkdir(exist_ok=True)
        mfile.write_text(json.dumps(market_result, indent=2))
        self.metadata["markets_count"] += 1
        self._save_metadata(self.metadata)
        self.audit.append({"event":"market_result_stored","market_id": market_id})
        return market_id


def demo_privatevault(vault_id: str = "client_demo", compliance: str = "RBI"):
    print("🔒 PrivateVault Demo")
    vault = VaultManager(vault_id=vault_id, encryption_enabled=True, compliance_mode=compliance)

    sample = {
        "persona_id": "IN-PER-000001",
        "identity": {
            "name": {"full_name": "Rahul Sharma", "nickname": "Rahul"},
            "demographics": {"age": 32, "gender": "male"},
            "geo": {"city": "Mumbai", "city_tier": "tier_1"},
            "income": {"monthly_household_income_inr": 120000}
        },
        "behavior": {"payments": {"preferred_payment_modes": ["upi", "card"], "cod_preference": 15}},
        "voice": {"sample_phrases": ["Bro this looks good", "Legit deal"]}
    }

    vault.store_persona(sample, "IN-PER-000001")
    got = vault.retrieve_persona("IN-PER-000001")

    print("Integrity:", "VERIFIED" if vault.audit.verify_integrity() else "FAILED")
    print("Name:", got["identity"]["name"]["full_name"])


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="PrivateVault Demo CLI")
    parser.add_argument("--vault-id", type=str, default="client_demo")
    parser.add_argument("--compliance", type=str, default="RBI")
    args = parser.parse_args()

    demo_privatevault(vault_id=args.vault_id, compliance=args.compliance)
