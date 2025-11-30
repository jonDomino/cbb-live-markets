"""Example usage of the refactored BigQuery sandbox."""
from core.bigquery_client import get_client
from core.market_queries import (
    build_complete_market_query,
    build_live_totals_query,
    build_pregame_closing_query
)
from core.schema_context import format_schema_for_prompt, get_context_for_agent
from config.books import get_live_book, get_pregame_book

# Example 1: Get schema context for a table
print("=" * 60)
print("Example 1: Get Schema Context")
print("=" * 60)
schema_text = format_schema_for_prompt("markets", "live")
print(schema_text[:500] + "...\n")

# Example 2: Build and execute a market query with defaults
print("=" * 60)
print("Example 2: Query Market Data (Default Books)")
print("=" * 60)
client = get_client()
query = build_complete_market_query()
print(f"Query built for {get_live_book()} live and {get_pregame_book()} pregame")
print(f"Executing query...")
df = client.query(query).to_dataframe()
print(f"Loaded {len(df):,} records from {df['eventId'].nunique()} games\n")

# Example 3: Custom query with different books
print("=" * 60)
print("Example 3: Custom Query with Different Books")
print("=" * 60)
custom_query = build_complete_market_query(
    live_book="FanDuel",
    pregame_book="Caesars",
    min_updates=15
)
print("Custom query built for FanDuel live and Caesars pregame")
print("(Not executing to avoid unnecessary query costs)\n")

# Example 4: Get full context for agent
print("=" * 60)
print("Example 4: Get Full Context for Agent")
print("=" * 60)
context = get_context_for_agent()
print(f"Context retrieved for {len(context)} datasets:")
for dataset, tables in context.items():
    print(f"  - {dataset}: {len(tables)} tables")

