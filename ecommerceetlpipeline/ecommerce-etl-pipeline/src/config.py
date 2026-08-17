"""Configuration management for ETL pipeline."""

import os
from pathlib import Path
from typing import Dict, Any
import yaml
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Base configuration."""

    # Paths
    PROJECT_ROOT = Path(__file__).parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    SQL_DIR = PROJECT_ROOT / "sql"
    LOG_DIR = PROJECT_ROOT / "logs"

    # Ensure directories exist
    LOG_DIR.mkdir(exist_ok=True)
    DATA_DIR.mkdir(exist_ok=True)

    # Database
    SOURCE_DB_HOST = os.getenv("SOURCE_DB_HOST", "localhost")
    SOURCE_DB_PORT = int(os.getenv("SOURCE_DB_PORT", "5432"))
    SOURCE_DB_USER = os.getenv("SOURCE_DB_USER", "postgres")
    SOURCE_DB_PASSWORD = os.getenv("SOURCE_DB_PASSWORD", "password")
    SOURCE_DB_NAME = os.getenv("SOURCE_DB_NAME", "source")

    WAREHOUSE_DB_HOST = os.getenv("WAREHOUSE_DB_HOST", "postgres-warehouse")
    WAREHOUSE_DB_PORT = int(os.getenv("WAREHOUSE_DB_PORT", "5432"))
    WAREHOUSE_DB_USER = os.getenv("WAREHOUSE_DB_USER", "warehouse")
    WAREHOUSE_DB_PASSWORD = os.getenv("WAREHOUSE_DB_PASSWORD", "warehouse123")
    WAREHOUSE_DB_NAME = os.getenv("WAREHOUSE_DB_NAME", "warehouse")

    # API Configuration
    API_BASE_URL = os.getenv("API_BASE_URL", "https://api.example.com")
    API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

    # Airflow
    AIRFLOW_DAG_DEFAULT_ARGS = {
        "owner": "data-engineer",
        "retries": 3,
        "retry_delay_minutes": 5,
        "email_on_failure": False,
        "email_on_retry": False,
    }

    @classmethod
    def get_source_connection_string(cls) -> str:
        """Get source database connection string."""
        return (
            f"postgresql://{cls.SOURCE_DB_USER}:{cls.SOURCE_DB_PASSWORD}"
            f"@{cls.SOURCE_DB_HOST}:{cls.SOURCE_DB_PORT}/{cls.SOURCE_DB_NAME}"
        )

    @classmethod
    def get_warehouse_connection_string(cls) -> str:
        """Get warehouse database connection string."""
        return (
            f"postgresql://{cls.WAREHOUSE_DB_USER}:{cls.WAREHOUSE_DB_PASSWORD}"
            f"@{cls.WAREHOUSE_DB_HOST}:{cls.WAREHOUSE_DB_PORT}/{cls.WAREHOUSE_DB_NAME}"
        )

    @classmethod
    def load_yaml_config(cls, filename: str) -> Dict[str, Any]:
        """Load YAML configuration file."""
        config_path = cls.PROJECT_ROOT / "config" / filename
        if config_path.exists():
            with open(config_path, "r") as f:
                return yaml.safe_load(f) or {}
        return {}


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    """Testing configuration."""

    DEBUG = True
    TESTING = True
    WAREHOUSE_DB_NAME = "warehouse_test"


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False
    TESTING = False


def get_config() -> Config:
    """Get configuration based on environment."""
    env = os.getenv("ENVIRONMENT", "development").lower()

    config_map = {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }

    return config_map.get(env, DevelopmentConfig)()
