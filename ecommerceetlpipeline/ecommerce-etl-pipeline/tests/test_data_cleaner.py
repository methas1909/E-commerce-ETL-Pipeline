"""Tests for data cleaner."""

import pytest
import pandas as pd
import numpy as np
import sys
sys.path.insert(0, "/opt/airflow")

from src.transformers.data_cleaner import DataCleaner


@pytest.fixture
def sample_dataframe():
    """Create sample DataFrame for testing."""
    return pd.DataFrame(
        {
            "order_id": [1, 2, 3, None, 5],
            "customer_id": [101, 102, 102, 104, 105],
            "amount": [100.0, 200.0, 150.0, 300.0, "invalid"],
            "date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"],
        }
    )


class TestDataCleaner:
    """Test DataCleaner class."""

    def test_remove_nulls(self, sample_dataframe):
        """Test null removal."""
        cleaner = DataCleaner()
        result = cleaner.remove_nulls(sample_dataframe, subset=["order_id"])

        assert len(result) == 4
        assert result["order_id"].isna().sum() == 0

    def test_remove_duplicates(self):
        """Test duplicate removal."""
        df = pd.DataFrame(
            {
                "order_id": [1, 1, 2, 2, 3],
                "customer_id": [101, 101, 102, 102, 103],
            }
        )

        cleaner = DataCleaner()
        result = cleaner.remove_duplicates(df, subset=["order_id"])

        assert len(result) == 3

    def test_normalize_text(self):
        """Test text normalization."""
        df = pd.DataFrame(
            {
                "name": ["  John Doe  ", "JANE SMITH", "bob johnson"],
                "email": ["JOHN@EXAMPLE.COM  ", "jane@example.com", " bob@example.com"],
            }
        )

        cleaner = DataCleaner()
        result = cleaner.normalize_text(df)

        assert result["name"].iloc[0] == "john doe"
        assert result["email"].iloc[0] == "john@example.com"

    def test_fill_nulls(self):
        """Test null filling."""
        df = pd.DataFrame(
            {
                "order_id": [1, 2, None, 4],
                "customer_id": [101, None, 103, 104],
            }
        )

        cleaner = DataCleaner()
        result = cleaner.fill_nulls(df, {"order_id": 0, "customer_id": 0})

        assert result["order_id"].isna().sum() == 0
        assert result["customer_id"].isna().sum() == 0
        assert result["order_id"].iloc[2] == 0

    def test_remove_outliers(self):
        """Test outlier removal."""
        df = pd.DataFrame(
            {
                "amount": [100, 105, 110, 115, 1000],  # 1000 is outlier
            }
        )

        cleaner = DataCleaner()
        result = cleaner.remove_outliers(df, "amount", threshold=3.0)

        assert len(result) == 4
        assert 1000 not in result["amount"].values
