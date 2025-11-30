# CBB BigQuery Sandbox

A sandbox project for querying and analyzing college basketball data from BigQuery, with a focus on finding edges in the second half CBB totals market.

## Project Structure

```
bigquery/
├── config/              # Configuration modules
│   ├── books.py         # Book settings (BetMGM, Unabated, etc.)
│   └── datasets.py      # Dataset configuration
├── core/                # Core utilities
│   ├── bigquery_client.py    # Shared BQ client
│   ├── market_queries.py     # Flexible query builder
│   └── schema_context.py     # Schema/context utilities
├── dashboard/           # Streamlit dashboard
│   ├── app.py           # Main dashboard application
│   └── plotting.py      # Plotting utilities
├── scripts/             # Utility scripts
│   └── generate_schema.py    # Schema documentation generator
├── docs/                # Documentation
│   └── datasets_tables.md    # Schema documentation
├── data/                # Reference data
│   └── table_samples/   # CSV samples for context
└── meatloaf.json        # BigQuery credentials
```

## Key Features

### 1. Context Retrieval
- **Schema Documentation**: Auto-generated `docs/datasets_tables.md` with all tables and columns
- **Schema Context Module**: `core/schema_context.py` provides programmatic access to table schemas
- **Table Samples**: CSV samples in `data/table_samples/` for quick reference

### 2. Market Data Queries
- **Flexible Query Builder**: `core/market_queries.py` allows easy querying of:
  - Live totals (configurable book)
  - Pregame closing totals (configurable book)
  - Combined queries with filters
- **Configurable Books**: Easy to switch or add books via `config/books.py`

### 3. Dashboard
- **Streamlit Dashboard**: Visualize total line progressions
- **Filters**: Date, team, closing total range, update count
- **Visualizations**: Live line vs closing total with color-coded shading

## Configuration

### Books Configuration (`config/books.py`)
Currently configured:
- **Live Book**: BetMGM (default)
- **Pregame Book**: Unabated (default)
- **Market Type**: Total (betType = 3)

To change books, modify the defaults in `config/books.py` or pass parameters to query functions.

### Datasets
Project works with three datasets:
- `cbb_2025` - Current season data
- `espn` - ESPN data
- `markets` - Betting market data

## Usage

### Running the Dashboard

```bash
streamlit run dashboard/app.py
```

### Generating Schema Documentation

```bash
python scripts/generate_schema.py
```

### Using the Query Builder

```python
from core.market_queries import build_complete_market_query
from core.bigquery_client import get_client

# Build query with defaults (BetMGM live, Unabated pregame)
query = build_complete_market_query()

# Or customize
query = build_complete_market_query(
    live_book="FanDuel",
    pregame_book="Caesars",
    min_updates=15
)

# Execute
client = get_client()
df = client.query(query).to_dataframe()
```

### Getting Schema Context

```python
from core.schema_context import format_schema_for_prompt, get_context_for_agent

# Get formatted schema for a table
schema_text = format_schema_for_prompt("markets", "live")
print(schema_text)

# Get full context for agent
context = get_context_for_agent()
```

## Requirements

See `requirements.txt` for dependencies.

Install with:
```bash
pip install -r requirements.txt
```

## Files to Remove (Obsolete)

The following files can be safely removed after migration:
- `plot_betmgm_total_progression.py`
- `run_betmgm_query.py`
- `query_betmgm_total_progression.sql`
- `query_with_closing_total.sql`
- `query_all_games_with_closing.sql` (replaced by query builder)
- `export_table_samples.py` (one-time script)
- `export_distinct_values.py` (one-time script)
- `list_datasets_tables.py` (replaced by `scripts/generate_schema.py`)
- `plot_helper.py` (moved to `dashboard/plotting.py`)
- `streamlit_dashboard.py` (moved to `dashboard/app.py`)
- `betmgm_total_line_progression.png` (generated output)

## Future Enhancements

- Support for multiple books in single query
- Additional market types (spreads, moneylines)
- Historical analysis tools
- Automated edge detection

