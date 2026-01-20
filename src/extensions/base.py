from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class ExtensionResult:
    name: str
    enabled: bool
    output: Dict[str, Any]
    meta: Dict[str, Any]


class Extension:
    """
    Safe extension contract:
    - optional
    - must not break existing pipeline
    - must return ExtensionResult
    """
    name: str = "extension"

    def run(self, payload: Dict[str, Any], ctx: Optional[Dict[str, Any]] = None) -> ExtensionResult:
        raise NotImplementedError
