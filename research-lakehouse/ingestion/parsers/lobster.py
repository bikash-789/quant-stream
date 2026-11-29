import csv
from datetime import datetime, timezone
import logging
from typing import Dict, Iterable, Iterator

from ingestion.models import EventType, MarketEvent, OrderSide, Venue
from ingestion.protocols import IEventParser

logger = logging.getLogger("LobsterParser")

_LOBSTER_TYPE_MAP: Dict[int, EventType] = {
    1: EventType.NEW_LIMIT_ORDER,
    2: EventType.CANCEL,
    3: EventType.DELETE,
    4: EventType.EXECUTE,
    5: EventType.HIDDEN_EXECUTE,
}

class LobsterParser(IEventParser):
    @property
    def supported_venue(self) -> Venue:
        return Venue.LOBSTER_NASDAQ

    def parse(
        self,
        stream: Iterable[str],
        symbol: str,
        date_anchor: datetime,
    ) -> Iterator[MarketEvent]:

        date_utc = date_anchor.replace(tzinfo=timezone.utc)
        midnight_epoch_ns = int(date_utc.timestamp() * 1e9)
        now_utc = datetime.now(timezone.utc)

        reader = csv.reader(stream)
        for row_num, row in enumerate(reader, start=1):
            if not row or len(row) < 6:
                continue

            try:
                seconds_from_midnight = float(row[0])
                event_type_raw = int(row[1])
                order_id = int(row[2])
                size = float(row[3])
                raw_price = float(row[4])
                direction = int(row[5])
            except ValueError as e:
                logger.warning(f"Skipping malformed data in Lobster at row {row_num}: {row} (error: {e})")
                continue

            real_price = raw_price / 10000.0
            event_ns = midnight_epoch_ns + int(seconds_from_midnight * 1e9)

            side = OrderSide.BID if direction == 1 else (
                OrderSide.ASK if direction == -1 else OrderSide.UNKNOWN
            )
            event_type = _LOBSTER_TYPE_MAP.get(event_type_raw, EventType.TRADE)

            yield MarketEvent(
                symbol=symbol,
                exchange_time_ns=event_ns,
                ingestion_time=now_utc,
                event_type=event_type,
                order_id=order_id,
                side=side,
                price=real_price,
                quantity=size,
            )
