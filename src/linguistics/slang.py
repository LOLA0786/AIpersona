from __future__ import annotations

from typing import Dict, List


REGIONAL_SLANG: Dict[str, Dict[str, List[str]]] = {
    "delhi": {
        "filler": ["bhai", "yaar", "scene", "sahi", "mast"],
        "reject": ["nahin yaar", "bhai ye toh bakwaas hai", "too corporate lag raha"],
        "approve": ["bhai sahi hai", "mast idea", "full paisa vasool"],
    },
    "mumbai": {
        "filler": ["bhidu", "scene", "solid", "apun", "ekdum"],
        "reject": ["yeh jamta nahi", "bhidu too much", "timepass lag raha"],
        "approve": ["ekdum solid", "apun ko pasand aaya", "bhidu mast"],
    },
    "chennai": {
        "filler": ["bro", "actually", "semma", "vera level"],
        "reject": ["bro too confusing", "semma corporate feel", "UX romba kashtam"],
        "approve": ["semma idea", "vera level", "bro super"],
    },
    "tier2": {
        "filler": ["bhai", "sahi", "simple", "trust"],
        "reject": ["bhai bharosa nahi hota", "zyada jhanjhat hai", "samajh nahi aaya"],
        "approve": ["bhai badiya", "simple hai", "trust ban raha"],
    },
}
