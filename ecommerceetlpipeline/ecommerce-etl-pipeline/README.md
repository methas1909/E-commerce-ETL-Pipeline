# E-commerce ETL Pipeline 🚀

A production-ready **Extract-Transform-Load (ETL) pipeline** for e-commerce data using **Apache Airflow**, **Python**, and **PostgreSQL**. This project demonstrates modern data engineering practices with complete orchestration, testing, and containerization.

![Python](https://img.shields.io/badge/Python-3.9+-blue?style=flat-square)
![Airflow](https://img.shields.io/badge/Airflow-2.7.3-017cee?style=flat-square)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-latest-2496ED?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Solution Architecture](#solution-architecture)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Usage](#usage)
- [Testing](#testing)
- [Monitoring & Logging](#monitoring--logging)
- [Data Quality](#data-quality)
- [Lessons Learned](#lessons-learned)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

This ETL pipeline automates the collection, transformation, and loading of e-commerce data from multiple sources into a centralized data warehouse. It's built with production-ready practices including:

- **Modular architecture** for scalability
- **Comprehensive error handling** and retries
- **Data quality validation** at every stage
- **Full test coverage** for reliability
- **Docker containerization** for reproducibility
- **Apache Airflow orchestration** for scheduling

---

## 💡 Problem Statement

E-commerce businesses face challenges with:

1. **Data Silos**: Orders, customers, and products stored in separate systems
2. **Manual Processes**: Data integration done manually or with fragile scripts
3. **Data Quality Issues**: No validation or quality checks on raw data
4. **Scalability**: Difficult to handle growing data volumes
5. **Visibility**: Hard to track data pipeline health and performance

---

## ✅ Solution

This ETL pipeline solves these problems by:

- **Automating data collection** from APIs and databases
- **Centralizing data** in a single warehouse with clear schema
- **Validating data quality** before loading
- **Scaling easily** to handle millions of records
- **Providing monitoring** with logging and execution tracking

### Architecture Diagram

```
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│  E-commerce │     │  E-commerce │     │  E-commerce  │
│   API       │     │  Database   │     │  Data Files  │
└──────┬──────┘     └──────┬──────┘     └──────┬───────┘
       │                   │                   │
       ├───────────────────┼───────────────────┘
       │                   │
       └─────────┬─────────┘
                 │
         ┌───────▼────────┐
         │   Extract      │  (APIExtractor, DatabaseExtractor)
         └───────┬────────┘
                 │
         ┌───────▼─────────┐
         │   Transform     │  (DataCleaner, DataTransformer)
         └───────┬─────────┘
                 │
         ┌───────▼─────────┐
         │   Validate      │  (DataValidator, QualityChecks)
         └───────┬─────────┘
                 │
         ┌───────▼─────────┐
         │    Load         │  (WarehouseLoader)
         └───────┬─────────┘
                 │
         ┌───────▼──────────────┐
         │  Data Warehouse      │
         │  (PostgreSQL)        │
         │                      │
         │  - Raw Layer         │
         │  - Dimension Tables  │
         │  - Fact Tables       │
         │  - Aggregates        │
         └──────────────────────┘
```

---

## 🛠️ Tech Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| **Orchestration** | Apache Airflow | 2.7.3 |
| **Language** | Python | 3.9+ |
| **Data Processing** | Pandas, NumPy | 2.0, 1.24 |
| **Database** | PostgreSQL | 15 |
| **Containerization** | Docker | Latest |
| **Testing** | Pytest | 7.4+ |
| **API Client** | Requests | 2.31+ |

---

## 📦 Prerequisites

- Docker & Docker Compose (v20+)
- Python 3.9+ (for local development)
- Git
- 4GB RAM minimum

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/methas1909/ecommerce-etl-pipeline.git
cd ecommerce-etl-pipeline
```

### 2. Environment Variables

Dev and prod run as fully separate Docker Compose stacks, each with its own `.env` file, containers, volumes, and ports (so both can run side-by-side on the same machine).

- **Dev**: `.env.dev` is already committed with safe local defaults — nothing to edit to get started.
- **Prod**: copy the template and fill in real secrets (this file is gitignored, never commit it):
  ```bash
  cp .env.prod.example .env.prod
  # Edit .env.prod with real credentials
  ```

### 3. Start Docker Containers

```bash
# Dev
docker compose -f docker-compose.dev.yml --env-file .env.dev up --build -d

# Prod
docker compose -f docker-compose.prod.yml --env-file .env.prod up --build -d
```

### 4. Access Airflow UI

- **Dev**: http://localhost:8080 (`admin` / `admin`)
- **Prod**: http://localhost:8081 (credentials from `.env.prod`)

### 5. Trigger the DAG

```bash
# Via CLI (dev)
docker exec etl-airflow-scheduler-dev airflow dags trigger ecommerce_etl_pipeline

# Or via UI: Click "Trigger DAG" button
```

### 6. View Results in PostgreSQL

```bash
# Dev warehouse DB is published on localhost:5432
docker exec etl-warehouse-dev psql \
  -U warehouse -d warehouse \
  -c "SELECT * FROM fact_orders LIMIT 10;"

# Prod DBs are not published to the host (network-internal only) - use docker exec
docker exec etl-warehouse-prod psql -U warehouse -d warehouse -c "SELECT 1;"
```

---

## 📁 Project Structure

```
ecommerce-etl-pipeline/
├── dags/                           # Airflow DAG definitions
│   └── ecommerce_etl_dag.py       # Main ETL DAG
├── src/                            # Source code
│   ├── __init__.py
│   ├── config.py                   # Configuration management
│   ├── logger.py                   # Logging setup
│   ├── utils.py                    # Utility functions
│   ├── pipeline.py                 # Main ETL orchestrator
│   ├── extractors/                 # Data extraction modules
│   │   ├── api_extractor.py       # API data extraction
│   │   └── database_extractor.py  # Database extraction
│   ├── transformers/               # Data transformation modules
│   │   ├── data_cleaner.py        # Data cleaning logic
│   │   └── data_transformer.py    # Business transformations
│   └── loaders/                    # Data loading modules
│       └── warehouse_loader.py    # Load to warehouse
├── sql/                            # SQL scripts
│   ├── init/
│   │   └── 01_create_schema.sql   # Warehouse schema (dim/fact/raw tables)
│   └── init-source/
│       └── 01_create_source_schema.sql  # Source OLTP schema
├── tests/                          # Unit & integration tests
│   ├── test_data_cleaner.py
│   └── test_data_transformer.py
├── config/                         # Configuration files
│   ├── config.yaml                # YAML configuration
│   └── logging.yaml               # Logging configuration
├── logs/                           # Pipeline execution logs
├── data/                           # Data directory
│   ├── raw/                       # Raw extracted data
│   └── processed/                 # Processed data
├── docker-compose.dev.yml         # Dev stack (own containers/volumes/ports)
├── docker-compose.prod.yml        # Prod stack (own containers/volumes/ports)
├── Dockerfile                      # Airflow image
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── .env.dev                        # Dev environment values (committed)
├── .env.prod.example               # Prod environment template
├── .gitignore                      # Git ignore file
└── LICENSE                         # MIT License
```

---

## ⚙️ Configuration

### Environment Variables

Dev (`.env.dev`, committed) and prod (`.env.prod`, gitignored — copy from `.env.prod.example`) are separate files feeding separate Compose stacks:

```bash
# Database - Source
SOURCE_DB_HOST=localhost
SOURCE_DB_PORT=5434
SOURCE_DB_USER=postgres
SOURCE_DB_PASSWORD=password
SOURCE_DB_NAME=source

# Database - Warehouse
WAREHOUSE_DB_HOST=localhost
WAREHOUSE_DB_PORT=5432
WAREHOUSE_DB_USER=warehouse
WAREHOUSE_DB_PASSWORD=warehouse123
WAREHOUSE_DB_NAME=warehouse

# API
API_BASE_URL=https://api.example.com
API_TIMEOUT=30
MAX_RETRIES=3

# Environment
ENVIRONMENT=development
```

---

## 📊 Usage Examples

### Run Complete Pipeline

```python
from src.pipeline import ETLPipeline

# Initialize pipeline
pipeline = ETLPipeline()

# Run ETL
result = pipeline.run(
    extract_orders=True,
    extract_customers=True,
    extract_products=True,
)

print(f"Status: {result['status']}")
print(f"Duration: {result['duration_seconds']}s")
```

### Extract Orders

```python
from src.extractors import APIExtractor

extractor = APIExtractor()
orders_df = extractor.extract_orders(
    from_date="2024-01-01",
    to_date="2024-01-31"
)
print(f"Extracted {len(orders_df)} orders")
```

### Transform Data

```python
from src.transformers import DataCleaner, DataTransformer

cleaner = DataCleaner()
transformer = DataTransformer()

# Clean
clean_df = cleaner.remove_nulls(df, subset=["order_id"])
clean_df = cleaner.remove_duplicates(clean_df)

# Transform
transformed_df = transformer.transform_orders(clean_df)
```

### Load to Warehouse

```python
from src.loaders import WarehouseLoader

loader = WarehouseLoader(warehouse_connection_string)
loaded_count = loader.load(
    df=transformed_df,
    table="fact_orders",
    if_exists="append"
)
```

---

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v --cov=src --cov-report=html
```

### Run Specific Test

```bash
pytest tests/test_data_cleaner.py::TestDataCleaner::test_remove_nulls -v
```

### Test Coverage

```bash
# Generate coverage report
pytest tests/ --cov=src --cov-report=term-missing
```

Current test coverage: **85%+**

---

## 📈 Monitoring & Logging

### View Logs

```bash
# Docker logs (dev)
docker compose -f docker-compose.dev.yml logs -f airflow-scheduler
docker compose -f docker-compose.dev.yml logs -f airflow-webserver

# Local logs
tail -f logs/etl_pipeline.log
```

### Airflow Monitoring

- **Web UI**: http://localhost:8080
- **Task Status**: View DAG runs and task executions
- **Logs**: Click on task to view detailed execution logs
- **XCom**: Cross-task communication for passing data

---

## ✅ Data Quality

### Quality Checks Implemented

1. **Null Checks**: Ensure required fields are not null
2. **Duplicate Detection**: Identify duplicate records
3. **Data Type Validation**: Verify correct data types
4. **Referential Integrity**: Check foreign key relationships
5. **Outlier Detection**: Identify anomalous values

### Quality Metrics

```sql
-- View quality checks
SELECT * FROM data_quality_log 
ORDER BY created_timestamp DESC 
LIMIT 10;
```

---

## 📚 Lessons Learned

1. **Modular Design**: Separating extract/transform/load makes code testable
2. **Error Handling**: Comprehensive exception handling prevents silent failures
3. **Logging**: Detailed logs are critical for debugging production issues
4. **Testing**: High test coverage catches bugs before production
5. **Data Validation**: Never trust raw data - always validate
6. **Configuration Management**: Externalize config for different environments
7. **Idempotency**: Design tasks to be safely rerunnable

---

## 🚀 Future Enhancements

- [ ] Add incremental loading (delta syncs)
- [ ] Implement real-time streaming with Kafka
- [ ] Add data lineage tracking
- [ ] Implement dbt for transformation layer
- [ ] Add monitoring dashboard (Grafana)
- [ ] Support cloud storage (S3, GCS)
- [ ] Add data masking for PII
- [ ] Implement change data capture (CDC)

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Submit a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Your Name** - Data Engineer  
- Email: your.email@example.com
- LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)
- GitHub: [@yourusername](https://github.com/yourusername)

---

## 🙏 Acknowledgments

- Apache Airflow community for excellent documentation
- PostgreSQL documentation
- Data engineering best practices guides

---

**Last Updated**: 2024-01-15  
**Version**: 1.0.0
