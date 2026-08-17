"""Extract data from REST APIs."""

from typing import Dict, List, Optional
from datetime import datetime
import requests
import pandas as pd

from src.config import get_config
from src.logger import setup_logger
from src.utils import retry_on_exception

logger = setup_logger(__name__)


class APIExtractor:
    """Extract data from REST APIs."""

    def __init__(self, base_url: str = None, headers: Dict = None):
        """
        Initialize API extractor.

        Args:
            base_url: Base URL for API
            headers: Optional headers to include in requests
        """
        config = get_config()
        self.base_url = base_url or config.API_BASE_URL
        self.timeout = config.API_TIMEOUT
        self.max_retries = config.MAX_RETRIES
        self.headers = headers or {"Content-Type": "application/json"}

    @retry_on_exception(max_retries=3, delay_seconds=5)
    def get(self, endpoint: str, params: Dict = None) -> Dict:
        """
        Make GET request to API.

        Args:
            endpoint: API endpoint
            params: Query parameters

        Returns:
            Response JSON
        """
        url = f"{self.base_url}/{endpoint}"
        logger.info(f"GET request to {url}")

        try:
            response = requests.get(
                url, headers=self.headers, params=params, timeout=self.timeout
            )
            response.raise_for_status()
            logger.info(f"Successfully fetched from {url}")
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed: {e}")
            raise

    def extract_orders(self, from_date: str = None, to_date: str = None) -> pd.DataFrame:
        """
        Extract orders from API.

        Args:
            from_date: Start date (YYYY-MM-DD)
            to_date: End date (YYYY-MM-DD)

        Returns:
            DataFrame with orders
        """
        logger.info("Extracting orders from API")

        params = {}
        if from_date:
            params["from_date"] = from_date
        if to_date:
            params["to_date"] = to_date

        try:
            data = self.get("orders", params=params)
            df = pd.DataFrame(data.get("orders", []))

            if df.empty:
                logger.warning("No orders returned from API")
                return df

            logger.info(f"Extracted {len(df)} orders")
            return df
        except Exception as e:
            logger.error(f"Failed to extract orders: {e}")
            raise

    def extract_customers(self) -> pd.DataFrame:
        """
        Extract customers from API.

        Returns:
            DataFrame with customers
        """
        logger.info("Extracting customers from API")

        try:
            data = self.get("customers")
            df = pd.DataFrame(data.get("customers", []))

            if df.empty:
                logger.warning("No customers returned from API")
                return df

            logger.info(f"Extracted {len(df)} customers")
            return df
        except Exception as e:
            logger.error(f"Failed to extract customers: {e}")
            raise

    def extract_products(self) -> pd.DataFrame:
        """
        Extract products from API.

        Returns:
            DataFrame with products
        """
        logger.info("Extracting products from API")

        try:
            data = self.get("products")
            df = pd.DataFrame(data.get("products", []))

            if df.empty:
                logger.warning("No products returned from API")
                return df

            logger.info(f"Extracted {len(df)} products")
            return df
        except Exception as e:
            logger.error(f"Failed to extract products: {e}")
            raise
