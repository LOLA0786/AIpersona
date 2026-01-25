"""
Open Persona Specification (OPS) v1.0
Standard format for persona definitions across tools
"""

from .ops_schema import OPSPersona, OPSProfile, OPSBehavior, OPSCognition
from .ops_converter import OPSConverter
from .ops_validator import OPSValidator

__all__ = [
    "OPSPersona",
    "OPSProfile",
    "OPSBehavior",
    "OPSCognition",
    "OPSConverter",
    "OPSValidator",
]

__version__ = "1.0.0"
