FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    AIRFLOW_HOME=/opt/airflow \
    AIRFLOW__CORE__UNIT_TEST_MODE=True \
    AIRFLOW__CORE__LOAD_EXAMPLES=False

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create airflow user
RUN useradd -ms /bin/bash airflow

# Set work directory
WORKDIR /opt/airflow

# Copy requirements
COPY requirements.txt requirements-app.txt ./

# Install Airflow + providers pinned against the official constraints file so
# transitive deps like Flask-Session stay at versions Airflow actually supports,
# then install the project's own deps separately (constraints only apply to Airflow)
RUN pip install --upgrade pip setuptools wheel && \
    pip install -r requirements.txt \
        --constraint "https://raw.githubusercontent.com/apache/airflow/constraints-2.7.3/constraints-3.11.txt" && \
    pip install -r requirements-app.txt

# Copy application code
COPY --chown=airflow:airflow . .

# Fix permissions
RUN chown -R airflow:airflow /opt/airflow

# Switch to airflow user
USER airflow

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8080/health', timeout=2)"

CMD ["airflow", "webserver"]
