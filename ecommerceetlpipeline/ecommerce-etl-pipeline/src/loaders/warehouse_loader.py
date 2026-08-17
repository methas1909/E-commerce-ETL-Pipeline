"""Load data into warehouse."""

from typing import Optional
import pandas as pd
from sqlalchemy import create_engine

from src.logger import setup_logger

logger = setup_logger(__name__)


class WarehouseLoader:
    """Load data into data warehouse."""

    def __init__(self, connection_string: str):
        """
        Initialize warehouse loader.

        Args:
            connection_string: Database connection string
        """
        self.connection_string = connection_string
        self.engine = create_engine(connection_string)

    def load(
        self,
        df: pd.DataFrame,
        table: str,
        if_exists: str = "append",
        index: bool = False,
    ) -> int:
        """
        Load DataFrame to warehouse table.

        Args:
            df: DataFrame to load
            table: Target table name
            if_exists: How to handle existing table ('fail', 'replace', 'append')
            index: Whether to write index

        Returns:
            Number of rows loaded
        """
        if df.empty:
            logger.warning(f"Empty DataFrame, skipping load to {table}")
            return 0

        try:
            logger.info(
                f"Loading {len(df)} rows to {table} (if_exists={if_exists})"
            )

            df.to_sql(table, self.engine, if_exists=if_exists, index=index)

            logger.info(f"Successfully loaded {len(df)} rows to {table}")
            return len(df)

        except Exception as e:
            logger.error(f"Failed to load data to {table}: {e}")
            raise

    def load_incremental(
        self,
        df: pd.DataFrame,
        table: str,
        key_column: str,
    ) -> dict:
        """
        Load data with incremental logic (upsert simulation).

        Args:
            df: DataFrame to load
            table: Target table name
            key_column: Column used as key for deduplication

        Returns:
            Dict with load statistics
        """
        logger.info(f"Incremental load to {table} using key {key_column}")

        try:
            # Read existing data
            query = f"SELECT {key_column} FROM {table}"
            existing_keys = set(
                pd.read_sql(query, self.engine)[key_column].values
            )

            # Filter to new records only
            df_new = df[~df[key_column].isin(existing_keys)]

            if df_new.empty:
                logger.info("No new records to load")
                return {"inserted": 0, "updated": 0, "total": len(df)}

            # Load new records
            loaded = self.load(df_new, table, if_exists="append")

            return {
                "inserted": loaded,
                "updated": 0,
                "total": len(df),
            }

        except Exception as e:
            logger.error(f"Incremental load failed: {e}")
            raise

    def close(self):
        """Close database connection."""
        self.engine.dispose()
        logger.info("Warehouse connection closed")
