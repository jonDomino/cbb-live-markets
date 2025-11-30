"""Flexible query builder for market data (live totals, pregame totals, etc.)."""
from config.books import (
    get_live_book, 
    get_pregame_book, 
    get_market_type,
    MARKET_TYPES,
    MARKET_TABLES
)
from config.datasets import get_project_id

PROJECT_ID = get_project_id()

def build_live_totals_query(
    live_book=None,
    min_updates=10,
    market_type=None
):
    """
    Build a query to get games with live total line data.
    
    Parameters:
    - live_book: Book name for live data (defaults to config default)
    - min_updates: Minimum number of line updates required
    - market_type: Market type (defaults to TOTAL)
    
    Returns:
    - SQL query string
    """
    if live_book is None:
        live_book = get_live_book()
    if market_type is None:
        market_type = get_market_type()
    
    query = f"""
    SELECT 
        eventId,
        MIN(awayTeamName) AS awayTeamName,
        MIN(homeTeamName) AS homeTeamName,
        MIN(eventStart) AS eventStart,
        COUNT(*) as num_updates
    FROM `{PROJECT_ID}.{MARKET_TABLES['LIVE']}`
    WHERE book = '{live_book}'
        AND betType = {market_type}
        AND market = 'total'
    GROUP BY eventId
    HAVING COUNT(*) >= {min_updates}
    """
    return query

def build_pregame_closing_query(
    pregame_book=None,
    market_type=None
):
    """
    Build a query to get closing pregame totals.
    
    Parameters:
    - pregame_book: Book name for pregame data (defaults to config default)
    - market_type: Market type (defaults to TOTAL)
    
    Returns:
    - SQL query string
    """
    if pregame_book is None:
        pregame_book = get_pregame_book()
    if market_type is None:
        market_type = get_market_type()
    
    query = f"""
    SELECT 
        eventId,
        points AS closing_total,
        modifiedOn AS closing_time
    FROM `{PROJECT_ID}.{MARKET_TABLES['PREGAME']}`
    WHERE book = '{pregame_book}'
        AND betType = {market_type}
        AND market = 'total'
        AND bet = 'Over'
    QUALIFY ROW_NUMBER() OVER (PARTITION BY eventId ORDER BY modifiedOn DESC) = 1
    """
    return query

def build_live_line_data_query(
    event_ids,
    live_book=None,
    market_type=None
):
    """
    Build a query to get live line data for specific events.
    
    Parameters:
    - event_ids: List of event IDs or SQL subquery
    - live_book: Book name for live data
    - market_type: Market type
    
    Returns:
    - SQL query string
    """
    if live_book is None:
        live_book = get_live_book()
    if market_type is None:
        market_type = get_market_type()
    
    # Handle event_ids - can be list or subquery
    if isinstance(event_ids, list):
        event_ids_str = ",".join(str(eid) for eid in event_ids)
        event_filter = f"eventId IN ({event_ids_str})"
    else:
        event_filter = f"eventId IN ({event_ids})"
    
    query = f"""
    SELECT 
        eventId,
        awayTeamName,
        homeTeamName,
        eventStart,
        modifiedOn AS line_update_time,
        points AS total_line,
        price AS over_price_american,
        decimal AS over_price_decimal,
        TIMESTAMP_DIFF(modifiedOn, eventStart, MINUTE) AS minutes_into_game
    FROM `{PROJECT_ID}.{MARKET_TABLES['LIVE']}`
    WHERE {event_filter}
        AND book = '{live_book}'
        AND betType = {market_type}
        AND market = 'total'
        AND bet = 'Over'
    ORDER BY eventId, line_update_time ASC
    """
    return query

def build_complete_market_query(
    live_book=None,
    pregame_book=None,
    min_updates=10,
    market_type=None
):
    """
    Build a complete query combining live data and pregame closing totals.
    
    Parameters:
    - live_book: Book name for live data
    - pregame_book: Book name for pregame data
    - min_updates: Minimum number of line updates
    - market_type: Market type
    
    Returns:
    - SQL query string
    """
    if live_book is None:
        live_book = get_live_book()
    if pregame_book is None:
        pregame_book = get_pregame_book()
    if market_type is None:
        market_type = get_market_type()
    
    query = f"""
    WITH games_with_live_data AS (
        {build_live_totals_query(live_book, min_updates, market_type)}
    ),
    closing_pregame_totals AS (
        {build_pregame_closing_query(pregame_book, market_type)}
    ),
    qualifying_games AS (
        SELECT 
            g.eventId,
            g.awayTeamName,
            g.homeTeamName,
            g.eventStart,
            g.num_updates,
            c.closing_total,
            c.closing_time
        FROM games_with_live_data g
        INNER JOIN closing_pregame_totals c ON g.eventId = c.eventId
        WHERE c.closing_total IS NOT NULL
    ),
    live_line_data AS (
        SELECT 
            l.eventId,
            l.awayTeamName,
            l.homeTeamName,
            l.eventStart,
            l.modifiedOn AS line_update_time,
            l.points AS total_line,
            l.price AS over_price_american,
            l.decimal AS over_price_decimal,
            TIMESTAMP_DIFF(l.modifiedOn, l.eventStart, MINUTE) AS minutes_into_game
        FROM `{PROJECT_ID}.{MARKET_TABLES['LIVE']}` l
        INNER JOIN qualifying_games qg ON l.eventId = qg.eventId
        WHERE l.book = '{live_book}'
            AND l.betType = {market_type}
            AND l.market = 'total'
            AND l.bet = 'Over'
    )
    SELECT 
        l.*,
        qg.closing_total AS closing_pregame_total,
        qg.closing_time,
        qg.num_updates
    FROM live_line_data l
    INNER JOIN qualifying_games qg ON l.eventId = qg.eventId
    ORDER BY l.eventId, l.line_update_time ASC
    """
    return query

