from typing import Dict, Type
from ingestion.models import Venue
from ingestion.protocols import IDataSource, IEventParser
from ingestion.parsers.lobster import LobsterParser
from ingestion.parsers.binance import BinanceTradesParser
from ingestion.sources.synthetic_source import SyntheticLobsterSource, SyntheticBinanceSource


class IngestionFactory:
    _PARSER_REGISTRY: Dict[Venue, Type[IEventParser]] = {
        Venue.LOBSTER_NASDAQ: LobsterParser,
        Venue.BINANCE_SPOT: BinanceTradesParser,
    }

    @classmethod
    def create_parser(cls, venue: Venue) -> IEventParser:
        parser_cls = cls._PARSER_REGISTRY.get(venue)
        if not parser_cls:
            raise ValueError(f"No parser registered for venue: {venue}")
        return parser_cls()

    @classmethod
    def register_parser(cls, venue: Venue, parser_cls: Type[IEventParser]) -> None:
        cls._PARSER_REGISTRY[venue] = parser_cls

    @classmethod
    def create_synthetic_source(cls, venue: Venue, num_events: int = 1000) -> IDataSource:
        if venue == Venue.LOBSTER_NASDAQ:
            return SyntheticLobsterSource(num_events=num_events)
        elif venue == Venue.BINANCE_SPOT:
            return SyntheticBinanceSource(num_events=num_events)
        else:
            raise ValueError(f"Synthetic source not implemented for: {venue}")
