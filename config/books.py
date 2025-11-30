"""Configuration for betting books and market data sources."""

# Book names as they appear in BigQuery
BOOKS = {
    "BETMGM": "BetMGM",
    "UNABATED": "Unabated",
    "FANDUEL": "FanDuel",
    "CAESARS": "Caesars",
    "DRAFTKINGS": "DraftKings",
    "CIRCA": "Circa",
    "HERITAGE": "Heritage",
    "BOOKMAKER": "Bookmaker",
}

# Market types
MARKET_TYPES = {
    "TOTAL": 3,
    "SPREAD": 2,
    "MONEYLINE": 1,
}

# Current default configuration
DEFAULT_LIVE_BOOK = BOOKS["BETMGM"]
DEFAULT_PREGAME_BOOK = BOOKS["UNABATED"]
DEFAULT_MARKET_TYPE = MARKET_TYPES["TOTAL"]

# Market table names
MARKET_TABLES = {
    "LIVE": "markets.live",
    "PREGAME": "markets.pregame",
    "FIRST_HALF": "markets.first_half",
    "SECOND_HALF": "markets.second_half",
}

def get_live_book():
    """Get the default live book."""
    return DEFAULT_LIVE_BOOK

def get_pregame_book():
    """Get the default pregame book."""
    return DEFAULT_PREGAME_BOOK

def get_market_type():
    """Get the default market type (total)."""
    return DEFAULT_MARKET_TYPE

def validate_book(book_name):
    """Validate that a book name exists in our configuration."""
    return book_name in BOOKS.values()

