"""Tests for data transformer."""

import pytest
import pandas as pd
from datetime import datetime
import sys
sys.path.insert(0, "/opt/airflow")

from src.transformers.data_transformer import DataTransformer


@pytest.fixture
def sample_orders_df():
    """Create sample orders DataFrame."""
    return pd.DataFrame(
        {
            "order_id": ["ORD001", "ORD002", "ORD003"],
            "customer_id": [101, 102, 103],
            "order_date": ["2024-01-01", "2024-01-02", "2024-01-03"],
            "total_amount": [100.0, 200.0, 150.0],
        }
    )


@pytest.fixture
def sample_customers_df():
    """Create sample customers DataFrame."""
    return pd.DataFrame(
        {
            "customer_id": [101, 102, 103],
            "first_name": ["John", "Jane", "Bob"],
            "last_name": ["Doe", "Smith", "Johnson"],
            "email": ["JOHN@EXAMPLE.COM", "jane@example.com", "BOB@EXAMPLE.COM"],
        }
    )


class TestDataTransformer:
    """Test DataTransformer class."""

    def test_transform_orders(self, sample_orders_df):
        """Test orders transformation."""
        transformer = DataTransformer()
        result = transformer.transform_orders(sample_orders_df)

        assert len(result) == 3
        assert "processed_at" in result.columns
        assert result["order_date"].dtype == "datetime64[ns]"
        assert result["total_amount"].dtype == float

    def test_transform_customers(self, sample_customers_df):
        """Test customers transformation."""
        transformer = DataTransformer()
        result = transformer.transform_customers(sample_customers_df)

        assert "full_name" in result.columns
        assert result["full_name"].iloc[0] == "john doe"
        assert "processed_at" in result.columns
        assert result["email"].iloc[0] == "john@example.com"

    def test_transform_products(self):
        """Test products transformation."""
        df = pd.DataFrame(
            {
                "product_id": ["P001", "P002"],
                "name": ["Product 1", "Product 2"],
                "price": [100.0, 200.0],
                "cost": [50.0, 100.0],
            }
        )

        transformer = DataTransformer()
        result = transformer.transform_products(df)

        assert "margin_pct" in result.columns
        assert result["margin_pct"].iloc[0] == 50.0  # (100-50)/100*100
        assert "processed_at" in result.columns

    def test_create_order_fact(self, sample_orders_df):
        """Test fact table creation."""
        transformer = DataTransformer()
        result = transformer.create_order_fact(sample_orders_df)

        assert len(result) == 3
        assert "order_id" in result.columns
        assert "customer_id" in result.columns
        assert "total_amount" in result.columns
