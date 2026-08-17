"""Extract data from databases."""

from typing import Optional
import pandas as pd
from sqlalchemy import create_engine, text

from src.logger import setup_logger

logger = setup_logger(__name__)


class DatabaseExtractor:
    """Extract data from databases."""

    def __init__(self, connection_string: str):
        """
        Initialize database extractor.

        Args:
            connection_string: Database connection string
        """
        self.connection_string = connection_string
        self.engine = create_engine(connection_string)

    def extract_table(self, table: str, limit: Optional[int] = None) -> pd.DataFrame:
        """
        Extract entire table from database.

        Args:
            table: Table name
            limit: Optional row limit

        Returns:
            DataFrame with table data
        """
        logger.info(f"Extracting table {table}")

        try:
            query = f"SELECT * FROM {table}"
            if limit:
                query += f" LIMIT {limit}"

            df = pd.read_sql(query, self.engine)
            logger.info(f"Extracted {len(df)} rows from {table}")
            return df
        except Exception as e:
            logger.error(f"Failed to extract {table}: {e}")
            raise

    def extract_query(self, query: str) -> pd.DataFrame:
        """
        Execute custom SQL query and return results.

        Args:
            query: SQL query

        Returns:
            DataFrame with query results
        """
        logger.info("Executing custom query")

        try:
            df = pd.read_sql(query, self.engine)
            logger.info(f"Query returned {len(df)} rows")
            return df
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise

    def close(self):
        """Close database connection."""
        self.engine.dispose()
        logger.info("Database connection closed")
