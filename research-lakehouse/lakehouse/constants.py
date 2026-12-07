# MinIO defaults
DEFAULT_MINIO_ENDPOINT = "http://localhost:9000"
DEFAULT_MINIO_ACCESS_KEY = "admin"
DEFAULT_MINIO_SECRET_KEY = "password123"
DEFAULT_MINIO_BUCKET = "market-data"
DEFAULT_MINIO_REGION = "us-east-1"

# Iceberg catalog defaults
DEFAULT_ICEBERG_CATALOG_NAME = "quant_lakehouse"
DEFAULT_ICEBERG_CATALOG_URI = "postgresql+psycopg2://postgres:postgres@localhost:5432/platform"
DEFAULT_ICEBERG_NAMESPACE = "market_data"
DEFAULT_ICEBERG_TABLE_NAME = "market_depth_ticks"
