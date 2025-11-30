# Project Refactoring Plan

## Current State Analysis

### Active Files (Keep)
- `streamlit_dashboard.py` - Main dashboard application
- `plot_helper.py` - Plotting utilities
- `query_all_games_with_closing.sql` - Main query (but needs to be parameterized)
- `datasets_tables.md` - Schema documentation
- `list_datasets_tables.py` - Schema generation script
- `meatloaf.json` - Credentials
- `table_samples/` - Reference data (keep for context)

### Obsolete Files (Remove)
- `plot_betmgm_total_progression.py` - Replaced by dashboard
- `run_betmgm_query.py` - Replaced by dashboard
- `query_betmgm_total_progression.sql` - Replaced by query_all_games_with_closing.sql
- `query_with_closing_total.sql` - Duplicate of above
- `export_table_samples.py` - One-time script (can archive)
- `export_distinct_values.py` - One-time script (can archive)
- `betmgm_total_line_progression.png` - Generated output (remove)

## Proposed Structure

```
bigquery/
├── config/
│   ├── __init__.py
│   ├── books.py          # Book configuration (BetMGM, Unabated, etc.)
│   └── datasets.py       # Dataset configuration
├── core/
│   ├── __init__.py
│   ├── bigquery_client.py  # Shared BQ client initialization
│   ├── market_queries.py   # Flexible query builder for markets
│   └── schema_context.py   # Schema/context retrieval utilities
├── dashboard/
│   ├── __init__.py
│   ├── app.py            # Main Streamlit app (renamed from streamlit_dashboard.py)
│   └── plotting.py       # Plotting utilities (renamed from plot_helper.py)
├── scripts/
│   ├── generate_schema.py  # Schema documentation generator
│   └── export_samples.py    # One-time export scripts (if needed)
├── queries/
│   └── market_totals.sql   # Parameterized query templates
├── docs/
│   ├── datasets_tables.md
│   └── README.md
├── data/
│   └── table_samples/      # Reference CSV samples
├── meatloaf.json
└── requirements.txt
```

## Key Improvements

### 1. Configuration Module (`config/books.py`)
- Centralized book settings
- Easy to add new books
- Support for multiple books per query type

### 2. Shared BQ Client (`core/bigquery_client.py`)
- Single source of truth for client initialization
- Caching support
- Reusable across all modules

### 3. Flexible Query Builder (`core/market_queries.py`)
- Parameterized queries
- Support for multiple books
- Easy to extend for different market types

### 4. Schema Context Module (`core/schema_context.py`)
- Pull table schemas on demand
- Get column info
- Support for agent context retrieval

### 5. Clean Separation
- Dashboard code separate from core utilities
- Queries in dedicated folder
- Scripts for maintenance tasks

## Migration Steps

1. Create new directory structure
2. Move and refactor files
3. Update imports
4. Test functionality
5. Remove obsolete files
6. Update documentation

