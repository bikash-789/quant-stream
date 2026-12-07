from dataclasses import dataclass
import os
from typing import Dict
from lakehouse.constants import (
    DEFAULT_ICEBERG_CATALOG_NAME,
    DEFAULT_ICEBERG_CATALOG_URI,
    DEFAULT_ICEBERG_NAMESPACE,
    DEFAULT_ICEBERG_TABLE_NAME,
    DEFAULT_MINIO_ACCESS_KEY,
    DEFAULT_MINIO_BUCKET,
    DEFAULT_MINIO_ENDPOINT,
    DEFAULT_MINIO_REGION,
    DEFAULT_MINIO_SECRET_KEY,
)


@dataclass(frozen=True)
class MinIOConfig:
    endpoint: str = DEFAULT_MINIO_ENDPOINT
    access_key: str = DEFAULT_MINIO_ACCESS_KEY
    secret_key: str = DEFAULT_MINIO_SECRET_KEY
    bucket: str = DEFAULT_MINIO_BUCKET
    region: str = DEFAULT_MINIO_REGION

    @property
    def warehouse_path(self) -> str:
        return f"s3://{self.bucket}/warehouse"

    @classmethod
    def from_env(cls) -> "MinIOConfig":
        return cls(
            endpoint=os.getenv("MINIO_ENDPOINT", DEFAULT_MINIO_ENDPOINT),
            access_key=os.getenv("MINIO_ACCESS_KEY", DEFAULT_MINIO_ACCESS_KEY),
            secret_key=os.getenv("MINIO_SECRET_KEY", DEFAULT_MINIO_SECRET_KEY),
            bucket=os.getenv("MINIO_BUCKET", DEFAULT_MINIO_BUCKET),
            region=os.getenv("MINIO_REGION", DEFAULT_MINIO_REGION),
        )


@dataclass(frozen=True)
class IcebergCatalogConfig:
    """Apache Iceberg catalog configuration backed by SQL metadata store and MinIO."""
    catalog_name: str = DEFAULT_ICEBERG_CATALOG_NAME
    catalog_uri: str = DEFAULT_ICEBERG_CATALOG_URI
    namespace: str = DEFAULT_ICEBERG_NAMESPACE
    table_name: str = DEFAULT_ICEBERG_TABLE_NAME
    minio: MinIOConfig = MinIOConfig()

    @property
    def full_table_identifier(self) -> str:
        return f"{self.namespace}.{self.table_name}"

    def to_pyiceberg_properties(self) -> Dict[str, str]:
        """Build property dictionary expected by PyIceberg SqlCatalog."""
        return {
            "type": "sql",
            "uri": self.catalog_uri,
            "warehouse": self.minio.warehouse_path,
            "s3.endpoint": self.minio.endpoint,
            "s3.access-key-id": self.minio.access_key,
            "s3.secret-access-key": self.minio.secret_key,
            "s3.region": self.minio.region,
            "s3.path-style-access": "true",
        }

    @classmethod
    def from_env(cls) -> "IcebergCatalogConfig":
        return cls(
            catalog_name=os.getenv("ICEBERG_CATALOG_NAME", DEFAULT_ICEBERG_CATALOG_NAME),
            catalog_uri=os.getenv("ICEBERG_CATALOG_URI", DEFAULT_ICEBERG_CATALOG_URI),
            namespace=os.getenv("ICEBERG_NAMESPACE", DEFAULT_ICEBERG_NAMESPACE),
            table_name=os.getenv("ICEBERG_TABLE_NAME", DEFAULT_ICEBERG_TABLE_NAME),
            minio=MinIOConfig.from_env(),
        )
