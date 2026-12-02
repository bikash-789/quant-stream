from enum import Enum

class UserAgent(str, Enum):
    """User agent for HTTP requests."""
    PSEUDO_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

class MarketTimes(float, Enum):
    US_EQUITIES_OPEN = 34200.0
    BINANCE_BASE_TIME = 1704067200000 # 2024-01-01 00:00:00 UTC as BASE time