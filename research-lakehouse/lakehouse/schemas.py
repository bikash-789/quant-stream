from dataclasses import dataclass
from typing import Any, List, Tuple


@dataclass(frozen=True)
class FieldSpec:
    field_id: int
    name: str
    field_type: str
    required: bool = True
    doc: str = ""


# Canonical bi-temporal schema for Point-in-Time market depth & tick events.
# Enforces strict separation between exchange_time (event time) and ingestion_time (system time).
MARKET_DEPTH_TICKS_FIELDS: Tuple[FieldSpec, ...] = (
    FieldSpec(1, "symbol", "string", True, "Ticker symbol (e.g. AAPL, SPY, BTCUSDT)"),
    FieldSpec(2, "venue", "string", True, "Origin market venue (e.g. LOBSTER_NASDAQ, BINANCE_SPOT)"),
    FieldSpec(3, "exchange_time", "timestamptz", True, "Event timestamp reported by exchange (UTC)"),
    FieldSpec(4, "exchange_time_ns", "long", True, "Exact nanosecond Unix epoch event timestamp"),
    FieldSpec(5, "ingestion_time", "timestamptz", True, "System timestamp when ingested into lakehouse"),
    FieldSpec(6, "event_type", "string", True, "Normalized market event type (NEW_LIMIT_ORDER, CANCEL, EXECUTE, etc.)"),
    FieldSpec(7, "order_id", "long", True, "Exchange order or trade identifier"),
    FieldSpec(8, "side", "string", True, "Order book side (BID, ASK, UNKNOWN)"),
    FieldSpec(9, "price", "double", True, "Normalized price in quote currency"),
    FieldSpec(10, "quantity", "double", True, "Order or trade quantity"),
)


def validate_bitemporal_contract(fields: Tuple[FieldSpec, ...]) -> None:
    """
    Guardrail validating that any market table schema enforces bi-temporal timestamps required to prevent look-ahead bias.
    """
    field_names = {f.name for f in fields}
    required_bitemporal = {"exchange_time", "ingestion_time"}
    missing = required_bitemporal - field_names
    if missing:
        raise ValueError(f"Schema violates bi-temporal PIT contract; missing fields: {sorted(missing)}")

    for f in fields:
        if f.name in required_bitemporal and not f.required:
            raise ValueError(f"Bi-temporal timestamp field '{f.name}' must be required (non-nullable)")


class IcebergSchemaBuilder:
    @staticmethod
    def build_market_depth_schema() -> Any:
        # construct the PyIceberg Schema for market_depth_ticks
        validate_bitemporal_contract(MARKET_DEPTH_TICKS_FIELDS)

        try:
            from pyiceberg.schema import Schema
            from pyiceberg.types import (
                DoubleType,
                LongType,
                NestedField,
                StringType,
                TimestamptzType,
            )
        except ImportError as e:
            raise ImportError("pyiceberg is required to build Iceberg schemas. Run `make setup-lakehouse`.") from e

        type_map = {
            "string": StringType(),
            "long": LongType(),
            "double": DoubleType(),
            "timestamptz": TimestamptzType(),
        }

        nested_fields: List[NestedField] = []
        for spec in MARKET_DEPTH_TICKS_FIELDS:
            iceberg_type = type_map.get(spec.field_type)
            if iceberg_type is None:
                raise ValueError(f"Unsupported Iceberg field type: {spec.field_type}")
            nested_fields.append(
                NestedField(
                    field_id=spec.field_id,
                    name=spec.name,
                    field_type=iceberg_type,
                    required=spec.required,
                    doc=spec.doc,
                )
            )

        return Schema(*nested_fields)

    @staticmethod
    def build_market_depth_partition_spec() -> Any:
        try:
            from pyiceberg.partitioning import PartitionField, PartitionSpec
            from pyiceberg.transforms import DayTransform, IdentityTransform
        except ImportError as e:
            raise ImportError("pyiceberg is required to build Iceberg partition specs. Run `make setup-lakehouse`.") from e

        return PartitionSpec(
            PartitionField(
                source_id=1,
                field_id=1000,
                transform=IdentityTransform(),
                name="symbol",
            ),
            PartitionField(
                source_id=3,
                field_id=1001,
                transform=DayTransform(),
                name="exchange_day",
            ),
        )
