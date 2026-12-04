from datetime import datetime
import logging
from typing import Optional

from ingestion.protocols import IDataSource, IEventParser, IEventSink

logger = logging.getLogger("IngestionPipeline")


class IngestionPipeline:
    def __init__(
        self,
        source: IDataSource,
        parser: IEventParser,
        sink: IEventSink,
        symbol: str,
        date_anchor: Optional[datetime] = None,
    ):
        self._source = source
        self._parser = parser
        self._sink = sink
        self._symbol = symbol
        self._date_anchor = date_anchor or datetime.now()

    def run(self) -> int:
        logger.info(
            f"Starting ingestion pipeline for {self._symbol} on venue {self._parser.supported_venue.value}"
        )

        with self._source.open_stream() as stream:
            event_generator = self._parser.parse(
                stream=stream,
                symbol=self._symbol,
                date_anchor=self._date_anchor,
            )
            count = self._sink.write(event_generator)

        logger.info(f"Ingestion completed: {count:,} events processed for {self._symbol}")
        return count
