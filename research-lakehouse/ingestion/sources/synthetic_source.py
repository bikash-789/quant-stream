from ingestion.constants import MarketTimes
from contextlib import contextmanager
from typing import Generator, Iterable

from ingestion.protocols import IDataSource


class SyntheticLobsterSource(IDataSource):
    def __init__(self, num_events: int = 1000, base_price_cents: int = 1500000):
        self._num_events = num_events
        self._base_price = base_price_cents
        self._base_seconds = MarketTimes.US_EQUITIES_OPEN.value

    @contextmanager
    def open_stream(self) -> Generator[Iterable[str], None, None]:
        def _generator():
            order_id_seq = 100000
            for i in range(self._num_events):
                event_time_sec = self._base_seconds + (i * 0.002)

                if i % 5 == 0:
                    event_type = 4  
                    order_id = order_id_seq - 2
                elif i % 4 == 0:
                    event_type = 2  
                    order_id = order_id_seq - 1
                elif i % 7 == 0:
                    event_type = 3
                    order_id = order_id_seq - 3
                else:
                    event_type = 1
                    order_id_seq += 1
                    order_id = order_id_seq

                direction = 1 if (i % 2 == 0) else -1
                size = 100 * ((i % 5) + 1)
                price = self._base_price + ((i % 10) * 100 if direction == 1 else -((i % 10) * 100))

                yield f"{event_time_sec:.9f},{event_type},{order_id},{size},{price},{direction}\n"

        yield _generator()


class SyntheticBinanceSource(IDataSource):
    def __init__(self, num_events: int = 1000, base_price: float = 42000.0):
        self._num_events = num_events
        self._base_price = base_price
        self._base_time_ms = MarketTimes.BINANCE_BASE_TIME.value

    @contextmanager
    def open_stream(self) -> Generator[Iterable[str], None, None]:
        def _generator():
            for i in range(self._num_events):
                trade_id = 1000000 + i
                t_ms = self._base_time_ms + (i * 100)
                price = round(self._base_price + (i % 20) * 0.5 - 5.0, 2)
                qty = round(0.01 + (i % 10) * 0.05, 4)
                quote_qty = round(price * qty, 4)
                is_buyer_maker = "true" if i % 2 == 0 else "false"
                yield f"{trade_id},{price},{qty},{quote_qty},{t_ms},{is_buyer_maker},true\n"

        yield _generator()
