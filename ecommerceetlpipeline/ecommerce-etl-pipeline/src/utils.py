"""Utility functions for ETL pipeline."""

import hashlib
from datetime import datetime, timedelta
from typing import Any, Optional
import pandas as pd
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.engine import Engine

from src.config import get_config
from src.logger import setup_logger

logger = setup_logger(__name__)


class DatabaseManager:
    """Manage database connections and operations."""

    def __init__(self, connection_string: str):
        """Initialize database manager."""
        self.connection_string = connection_string
        self.engine: Optional[Engine] = None

    def __enter__(self):
        """Context manager entry."""
        self.engine = create_engine(self.connection_string)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.engine:
            self.engine.dispose()

    def execute_query(self, query: str) -> Any:
        """Execute a SQL query and return results."""
        if not self.engine:
            self.engine = create_engine(self.connection_string)

        try:
            with self.engine.connect() as connection:
                result = connection.execute(text(query))
                connection.commit()
                return result.fetchall()
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise

    def load_data(self, df: pd.DataFrame, table: str, if_exists: str = "append"):
        """Load dataframe to database."""
        if not self.engine:
            self.engine = create_engine(self.connection_string)

        try:
            logger.info(f"Loading {len(df)} rows to {table}")
            df.to_sql(table, self.engine, if_exists=if_exists, index=False)
            logger.info(f"Successfully loaded to {table}")
        except Exception as e:
            logger.error(f"Failed to load data: {e}")
            raise

    def table_exists(self, table: str) -> bool:
        """Check if table exists."""
        if not self.engine:
            self.engine = create_engine(self.connection_string)

        inspector = inspect(self.engine)
        return table in inspector.get_table_names()


class DataValidator:
    """Validate data quality."""

    @staticmethod
    def check_nulls(df: pd.DataFrame, required_columns: list) -> dict:
        """Check for null values in required columns."""
        results = {}
        for col in required_columns:
            null_count = df[col].isna().sum()
            results[col] = {
                "null_count": int(null_count),
                "null_percentage": float(null_count / len(df) * 100),
                "passed": null_count == 0,
            }
        return results

    @staticmethod
    def check_duplicates(df: pd.DataFrame, subset: list = None) -> dict:
        """Check for duplicate records."""
        if subset:
            duplicates = df.duplicated(subset=subset).sum()
        else:
            duplicates = df.duplicated().sum()

        return {
            "duplicate_count": int(duplicates),
            "duplicate_percentage": float(duplicates / len(df) * 100),
            "passed": duplicates == 0,
        }

    @staticmethod
    def check_data_types(df: pd.DataFrame, expected_types: dict = None) -> dict:
        """Check data types."""
        results = {}
        for col in df.columns:
            results[col] = str(df[col].dtype)
        return results


class DateUtils:
    """Date utility functions."""

    @staticmethod
    def get_yesterday() -> datetime:
        """Get yesterday's date."""
        return datetime.now() - timedelta(days=1)

    @staticmethod
    def get_last_n_days(n: int) -> datetime:
        """Get date n days ago."""
        return datetime.now() - timedelta(days=n)

    @staticmethod
    def get_month_start() -> datetime:
        """Get first day of current month."""
        today = datetime.now()
        return today.replace(day=1)


def generate_hash(data: str) -> str:
    """Generate MD5 hash of data."""
    return hashlib.md5(data.encode()).hexdigest()


def retry_on_exception(max_retries: int = 3, delay_seconds: int = 5):
    """Decorator to retry function on exception."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            import time

            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        logger.error(f"Max retries exceeded: {e}")
                        raise
                    logger.warning(
                        f"Attempt {attempt + 1} failed, retrying in {delay_seconds}s: {e}"
                    )
                    time.sleep(delay_seconds)

        return wrapper

    return decorator
