"""Data transformation business logic."""

from typing import Optional
from datetime import datetime
import pandas as pd

from src.logger import setup_logger
from src.utils import DataValidator

logger = setup_logger(__name__)


class DataTransformer:
    """Transform raw data into business-ready format."""

    @staticmethod
    def transform_orders(df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform raw orders data.

        Args:
            df: Raw orders DataFrame

        Returns:
            Transformed orders DataFrame
        """
        logger.info("Transforming orders data")

        # Ensure required columns exist
        required_cols = ["order_id", "customer_id", "order_date", "total_amount"]
        if not all(col in df.columns for col in required_cols):
            logger.warning(f"Missing required columns: {required_cols}")

        # Convert data types
        df["order_date"] = pd.to_datetime(df["order_date"])
        df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")
        df["order_id"] = df["order_id"].astype(str)
        df["customer_id"] = df["customer_id"].astype(str)

        # Add transformation columns
        df["processed_at"] = datetime.now()
        df["amount_usd"] = df["total_amount"]  # Assume USD

        logger.info(f"Transformed {len(df)} orders")
        return df

    @staticmethod
    def transform_customers(df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform raw customers data.

        Args:
            df: Raw customers DataFrame

        Returns:
            Transformed customers DataFrame
        """
        logger.info("Transforming customers data")

        # Standardize column names
        df.columns = df.columns.str.lower().str.strip()

        # Create full name from first/last name
        if "first_name" in df.columns and "last_name" in df.columns:
            df["full_name"] = df["first_name"] + " " + df["last_name"]

        # Standardize email
        if "email" in df.columns:
            df["email"] = df["email"].str.lower().str.strip()

        # Add created_at if missing
        if "created_at" not in df.columns:
            df["created_at"] = datetime.now()
        else:
            df["created_at"] = pd.to_datetime(df["created_at"])

        df["processed_at"] = datetime.now()

        logger.info(f"Transformed {len(df)} customers")
        return df

    @staticmethod
    def transform_products(df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform raw products data.

        Args:
            df: Raw products DataFrame

        Returns:
            Transformed products DataFrame
        """
        logger.info("Transforming products data")

        # Standardize column names
        df.columns = df.columns.str.lower().str.strip()

        # Convert numeric columns
        numeric_cols = ["price", "cost", "quantity_in_stock"]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Calculate margin
        if "price" in df.columns and "cost" in df.columns:
            df["margin_pct"] = (
                (df["price"] - df["cost"]) / df["price"] * 100
            ).round(2)

        df["processed_at"] = datetime.now()

        logger.info(f"Transformed {len(df)} products")
        return df

    @staticmethod
    def create_order_fact(
        orders_df: pd.DataFrame,
        order_items_df: pd.DataFrame = None,
    ) -> pd.DataFrame:
        """
        Create fact table for orders.

        Args:
            orders_df: Orders DataFrame
            order_items_df: Order items DataFrame

        Returns:
            Order fact table
        """
        logger.info("Creating order fact table")

        # Group by order
        fact_df = orders_df.groupby("order_id").agg(
            {
                "customer_id": "first",
                "order_date": "first",
                "total_amount": "sum",
                "processed_at": "first",
            }
        ).reset_index()

        logger.info(f"Created fact table with {len(fact_df)} rows")
        return fact_df
