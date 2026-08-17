"""Main ETL Pipeline."""

from datetime import datetime
from typing import Dict, Optional
import pandas as pd

from src.config import get_config
from src.logger import setup_logger
from src.extractors import APIExtractor
from src.transformers import DataCleaner, DataTransformer
from src.loaders import WarehouseLoader
from src.utils import DataValidator

logger = setup_logger(__name__)


class ETLPipeline:
    """Main ETL Pipeline for e-commerce data."""

    def __init__(self):
        """Initialize ETL pipeline."""
        self.config = get_config()
        self.start_time = None
        self.end_time = None
        self.execution_results = {}

    def extract_orders(self, from_date: str = None, to_date: str = None) -> pd.DataFrame:
        """
        Extract orders from API.

        Args:
            from_date: Start date (YYYY-MM-DD)
            to_date: End date (YYYY-MM-DD)

        Returns:
            Raw orders DataFrame
        """
        logger.info("=" * 80)
        logger.info("EXTRACTING ORDERS")
        logger.info("=" * 80)

        try:
            extractor = APIExtractor()
            df = extractor.extract_orders(from_date=from_date, to_date=to_date)

            self.execution_results["extract_orders"] = {
                "status": "success",
                "records": len(df),
                "timestamp": datetime.now(),
            }

            return df

        except Exception as e:
            logger.error(f"Order extraction failed: {e}")
            self.execution_results["extract_orders"] = {
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now(),
            }
            raise

    def extract_customers(self) -> pd.DataFrame:
        """Extract customers from API."""
        logger.info("EXTRACTING CUSTOMERS")

        try:
            extractor = APIExtractor()
            df = extractor.extract_customers()

            self.execution_results["extract_customers"] = {
                "status": "success",
                "records": len(df),
                "timestamp": datetime.now(),
            }

            return df

        except Exception as e:
            logger.error(f"Customer extraction failed: {e}")
            self.execution_results["extract_customers"] = {
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now(),
            }
            raise

    def extract_products(self) -> pd.DataFrame:
        """Extract products from API."""
        logger.info("EXTRACTING PRODUCTS")

        try:
            extractor = APIExtractor()
            df = extractor.extract_products()

            self.execution_results["extract_products"] = {
                "status": "success",
                "records": len(df),
                "timestamp": datetime.now(),
            }

            return df

        except Exception as e:
            logger.error(f"Product extraction failed: {e}")
            self.execution_results["extract_products"] = {
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now(),
            }
            raise

    def transform_orders(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform and clean orders data.

        Args:
            df: Raw orders DataFrame

        Returns:
            Transformed orders DataFrame
        """
        logger.info("=" * 80)
        logger.info("TRANSFORMING ORDERS")
        logger.info("=" * 80)

        try:
            cleaner = DataCleaner()
            transformer = DataTransformer()

            # Clean
            df = cleaner.remove_nulls(df, subset=["order_id", "customer_id"])
            df = cleaner.remove_duplicates(df, subset=["order_id"])
            df = cleaner.standardize_dtypes(
                df, {"order_id": str, "total_amount": float}
            )

            # Transform
            df = transformer.transform_orders(df)

            logger.info(f"Transformation complete: {len(df)} rows")
            self.execution_results["transform_orders"] = {
                "status": "success",
                "records": len(df),
                "timestamp": datetime.now(),
            }

            return df

        except Exception as e:
            logger.error(f"Order transformation failed: {e}")
            self.execution_results["transform_orders"] = {
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now(),
            }
            raise

    def validate_orders(self, df: pd.DataFrame) -> Dict:
        """
        Validate orders data quality.

        Args:
            df: Orders DataFrame to validate

        Returns:
            Validation results
        """
        logger.info("VALIDATING ORDERS")

        validator = DataValidator()

        # Run validations
        null_check = validator.check_nulls(df, ["order_id", "customer_id"])
        duplicate_check = validator.check_duplicates(df, ["order_id"])

        results = {
            "null_check": null_check,
            "duplicate_check": duplicate_check,
            "total_rows": len(df),
            "timestamp": datetime.now(),
        }

        logger.info(f"Validation results: {results}")

        self.execution_results["validate_orders"] = {
            "status": "success",
            "results": results,
            "timestamp": datetime.now(),
        }

        return results

    def load_orders(self, df: pd.DataFrame, table: str = "raw_orders") -> int:
        """
        Load orders to warehouse.

        Args:
            df: Orders DataFrame
            table: Target table name

        Returns:
            Number of rows loaded
        """
        logger.info("=" * 80)
        logger.info(f"LOADING ORDERS TO {table}")
        logger.info("=" * 80)

        try:
            loader = WarehouseLoader(self.config.get_warehouse_connection_string())
            loaded_count = loader.load(df, table, if_exists="append")
            loader.close()

            self.execution_results["load_orders"] = {
                "status": "success",
                "records_loaded": loaded_count,
                "table": table,
                "timestamp": datetime.now(),
            }

            return loaded_count

        except Exception as e:
            logger.error(f"Order loading failed: {e}")
            self.execution_results["load_orders"] = {
                "status": "failed",
                "error": str(e),
                "timestamp": datetime.now(),
            }
            raise

    def run(
        self,
        extract_orders: bool = True,
        extract_customers: bool = True,
        extract_products: bool = True,
        from_date: str = None,
        to_date: str = None,
    ) -> Dict:
        """
        Run complete ETL pipeline.

        Args:
            extract_orders: Whether to extract orders
            extract_customers: Whether to extract customers
            extract_products: Whether to extract products
            from_date: Optional start date for orders
            to_date: Optional end date for orders

        Returns:
            Execution results
        """
        self.start_time = datetime.now()
        logger.info("\n" + "=" * 80)
        logger.info("STARTING E-COMMERCE ETL PIPELINE")
        logger.info(f"Start Time: {self.start_time}")
        logger.info("=" * 80 + "\n")

        try:
            # Extract
            if extract_orders:
                orders_df = self.extract_orders(from_date=from_date, to_date=to_date)

                # Transform
                orders_df = self.transform_orders(orders_df)

                # Validate
                self.validate_orders(orders_df)

                # Load
                self.load_orders(orders_df)

            # Add customers and products extraction here if needed
            if extract_customers:
                logger.info("Customer extraction not yet implemented")

            if extract_products:
                logger.info("Product extraction not yet implemented")

            self.end_time = datetime.now()
            duration = (self.end_time - self.start_time).total_seconds()

            logger.info("\n" + "=" * 80)
            logger.info("PIPELINE COMPLETED SUCCESSFULLY")
            logger.info(f"Duration: {duration:.2f} seconds")
            logger.info("=" * 80 + "\n")

            return {
                "status": "success",
                "start_time": self.start_time,
                "end_time": self.end_time,
                "duration_seconds": duration,
                "results": self.execution_results,
            }

        except Exception as e:
            self.end_time = datetime.now()
            duration = (self.end_time - self.start_time).total_seconds()

            logger.error(f"\nPipeline failed after {duration:.2f} seconds: {e}")

            return {
                "status": "failed",
                "error": str(e),
                "start_time": self.start_time,
                "end_time": self.end_time,
                "duration_seconds": duration,
                "results": self.execution_results,
            }
