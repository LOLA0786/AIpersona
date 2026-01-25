"""
Configuration Management
Production-level configuration loader with validation and environment support
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class AppConfig:
    """Application configuration"""
    name: str = "AIpersona"
    version: str = "1.0.0"
    environment: str = "production"
    debug: bool = False


@dataclass
class PathsConfig:
    """File paths configuration"""
    personas: str = "data/production_personas"
    markets: str = "results/markets"
    ops_export: str = "data/ops_personas"
    backups: str = "data/backups"
    logs: str = "logs"
    temp: str = "data/temp"


@dataclass
class PersonaGenerationConfig:
    """Persona generation configuration"""
    default_count: int = 100
    seed: Optional[int] = None
    schema_version: str = "0.1"
    tier_distribution: Dict[str, float] = field(default_factory=lambda: {
        "tier_1": 0.30,
        "tier_2": 0.40,
        "tier_3": 0.30
    })
    quality: Dict[str, float] = field(default_factory=lambda: {
        "min_score": 0.75,
        "max_score": 0.95
    })
    dna: Dict[str, Any] = field(default_factory=lambda: {
        "max_duplicates": 10,
        "uniqueness_check": True
    })


@dataclass
class MarketSimulationConfig:
    """Market simulation configuration"""
    default_rounds: int = 7
    min_rounds: int = 3
    max_rounds: int = 15
    bayesian: Dict[str, float] = field(default_factory=lambda: {
        "prior_std_min": 0.10,
        "prior_std_max": 0.25,
        "update_weight_min": 0.15,
        "update_weight_max": 0.65,
        "confidence_threshold_high": 0.75,
        "confidence_threshold_medium": 0.50
    })


@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    handlers: Dict[str, Dict[str, Any]] = field(default_factory=dict)


@dataclass
class Config:
    """Main configuration container"""
    app: AppConfig = field(default_factory=AppConfig)
    paths: PathsConfig = field(default_factory=PathsConfig)
    persona_generation: PersonaGenerationConfig = field(default_factory=PersonaGenerationConfig)
    market_simulation: MarketSimulationConfig = field(default_factory=MarketSimulationConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    raw: Dict[str, Any] = field(default_factory=dict)


class ConfigLoader:
    """
    Configuration loader with environment variable override support

    Usage:
        config = ConfigLoader.load()
        personas_path = config.paths.personas
    """

    _instance: Optional[Config] = None
    _config_path: Optional[Path] = None

    @classmethod
    def load(cls, config_path: Optional[str] = None) -> Config:
        """
        Load configuration from YAML file

        Args:
            config_path: Path to config.yaml (default: root/config.yaml)

        Returns:
            Config object

        Raises:
            FileNotFoundError: If config file not found
            ValueError: If config validation fails
        """
        if cls._instance is not None and config_path == cls._config_path:
            return cls._instance

        if config_path is None:
            # Try to find config.yaml in project root
            current = Path(__file__).parent.parent.parent
            config_path = current / "config.yaml"
        else:
            config_path = Path(config_path)

        if not config_path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(config_path, "r") as f:
            raw_config = yaml.safe_load(f)

        # Apply environment variable overrides
        raw_config = cls._apply_env_overrides(raw_config)

        # Validate configuration
        cls._validate_config(raw_config)

        # Build config object
        config = Config(
            app=AppConfig(**raw_config.get("app", {})),
            paths=PathsConfig(**raw_config.get("paths", {})),
            persona_generation=PersonaGenerationConfig(
                **raw_config.get("persona_generation", {})
            ),
            market_simulation=MarketSimulationConfig(
                **raw_config.get("market_simulation", {})
            ),
            logging=LoggingConfig(**raw_config.get("logging", {})),
            raw=raw_config
        )

        cls._instance = config
        cls._config_path = config_path

        return config

    @staticmethod
    def _apply_env_overrides(config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply environment variable overrides

        Environment variables format: AIPERSONA_<SECTION>_<KEY>
        Example: AIPERSONA_APP_DEBUG=true
        """
        prefix = "AIPERSONA_"

        for key, value in os.environ.items():
            if key.startswith(prefix):
                # Parse env var: AIPERSONA_APP_DEBUG -> ["app", "debug"]
                parts = key[len(prefix):].lower().split("_", 1)

                if len(parts) == 2:
                    section, subkey = parts

                    if section in config:
                        # Convert value to appropriate type
                        if value.lower() in ["true", "false"]:
                            value = value.lower() == "true"
                        elif value.isdigit():
                            value = int(value)
                        elif value.replace(".", "", 1).isdigit():
                            value = float(value)

                        config[section][subkey] = value

        return config

    @staticmethod
    def _validate_config(config: Dict[str, Any]) -> None:
        """
        Validate configuration values

        Raises:
            ValueError: If validation fails
        """
        # Validate tier distribution sums to 1.0
        if "persona_generation" in config:
            tier_dist = config["persona_generation"].get("tier_distribution", {})
            total = sum(tier_dist.values())
            if abs(total - 1.0) > 0.01:
                raise ValueError(
                    f"Tier distribution must sum to 1.0, got {total}"
                )

        # Validate rounds
        if "market_simulation" in config:
            min_r = config["market_simulation"].get("min_rounds", 3)
            max_r = config["market_simulation"].get("max_rounds", 15)
            if min_r > max_r:
                raise ValueError(
                    f"min_rounds ({min_r}) > max_rounds ({max_r})"
                )

    @classmethod
    def get(cls, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-separated path

        Args:
            key_path: Dot-separated path (e.g., "app.debug")
            default: Default value if not found

        Returns:
            Configuration value or default

        Example:
            debug = ConfigLoader.get("app.debug", False)
        """
        config = cls.load()
        parts = key_path.split(".")

        value = config.raw
        for part in parts:
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return default

        return value


# Global config instance getter
def get_config() -> Config:
    """Get global configuration instance"""
    return ConfigLoader.load()
