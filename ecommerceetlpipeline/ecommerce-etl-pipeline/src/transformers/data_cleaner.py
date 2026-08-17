"""Data cleaning and validation."""

from typing import List, Optional
import pandas as pd
import numpy as np

from src.logger import setup_logger

logger = setup_logger(__name__)


class DataCleaner:
    """Clean and validate data."""

    @staticmethod
    def remove_nulls(
        df: pd.DataFrame, subset: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Remove rows with null values.

        Args:
            df: Input DataFrame
            subset: Columns to check for nulls

        Returns:
            DataFrame without nulls
        """
        initial_rows = len(df)
        df_clean = df.dropna(subset=subset if subset else df.columns)
        removed_rows = initial_rows - len(df_clean)

        logger.info(f"Removed {removed_rows} rows with null values")
        return df_clean

    @staticmethod
    def remove_duplicates(
        df: pd.DataFrame, subset: Optional[List[str]] = None, keep: str = "first"
    ) -> pd.DataFrame:
        """
        Remove duplicate rows.

        Args:
            df: Input DataFrame
            subset: Columns to consider for duplicates
            keep: Which duplicate to keep ('first', 'last', False)

        Returns:
            DataFrame without duplicates
        """
        initial_rows = len(df)
        df_clean = df.drop_duplicates(subset=subset, keep=keep)
        removed_rows = initial_rows - len(df_clean)

        logger.info(f"Removed {removed_rows} duplicate rows")
        return df_clean

    @staticmethod
    def standardize_dtypes(df: pd.DataFrame, dtype_map: dict = None) -> pd.DataFrame:
        """
        Standardize data types.

        Args:
            df: Input DataFrame
            dtype_map: Dictionary mapping columns to dtypes

        Returns:
            DataFrame with standardized types
        """
        if dtype_map:
            for col, dtype in dtype_map.items():
                if col in df.columns:
                    try:
                        df[col] = df[col].astype(dtype)
                        logger.info(f"Converted {col} to {dtype}")
                    except Exception as e:
                        logger.warning(f"Failed to convert {col}: {e}")
        return df

    @staticmethod
    def normalize_text(df: pd.DataFrame, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Normalize text columns (lowercase, strip whitespace).

        Args:
            df: Input DataFrame
            columns: Text columns to normalize

        Returns:
            DataFrame with normalized text
        """
        if columns is None:
            columns = df.select_dtypes(include=["object"]).columns

        for col in columns:
            if col in df.columns:
                df[col] = df[col].str.lower().str.strip()
                logger.info(f"Normalized text in {col}")

        return df

    @staticmethod
    def fill_nulls(df: pd.DataFrame, fill_values: dict) -> pd.DataFrame:
        """
        Fill null values with specified values.

        Args:
            df: Input DataFrame
            fill_values: Dict mapping columns to fill values

        Returns:
            DataFrame with filled nulls
        """
        df_filled = df.fillna(fill_values)
        logger.info(f"Filled null values: {fill_values}")
        return df_filled

    @staticmethod
    def remove_outliers(
        df: pd.DataFrame, column: str, threshold: float = 3.0
    ) -> pd.DataFrame:
        """
        Remove outliers using z-score.

        Args:
            df: Input DataFrame
            column: Column to check for outliers
            threshold: Z-score threshold

        Returns:
            DataFrame without outliers
        """
        initial_rows = len(df)

        z_scores = np.abs((df[column] - df[column].mean()) / df[column].std())
        df_clean = df[z_scores < threshold]

        removed_rows = initial_rows - len(df_clean)
        logger.info(f"Removed {removed_rows} outlier rows from {column}")

        return df_clean
