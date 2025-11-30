# Migration Guide

## Step 1: Create Directory Structure

The new structure has been created. Verify these directories exist:
- `config/`
- `core/`
- `dashboard/`
- `scripts/`
- `docs/` (create if needed)
- `data/` (move table_samples here)

## Step 2: Move Data Directory

```bash
# Move table_samples to data directory
mkdir -p data
mv table_samples data/
```

## Step 3: Move Documentation

```bash
# Create docs directory and move markdown
mkdir -p docs
mv datasets_tables.md docs/
mv README_DASHBOARD.md docs/  # Optional: merge into main README
```

## Step 4: Test New Structure

### Test the dashboard:
```bash
streamlit run dashboard/app.py
```

### Test schema generation:
```bash
python scripts/generate_schema.py
```

### Test query builder:
```python
from core.market_queries import build_complete_market_query
from core.bigquery_client import get_client

client = get_client()
query = build_complete_market_query()
df = client.query(query).to_dataframe()
print(f"Loaded {len(df)} records")
```

## Step 5: Remove Obsolete Files

After verifying everything works, remove these files:

```bash
# Obsolete scripts
rm plot_betmgm_total_progression.py
rm run_betmgm_query.py
rm list_datasets_tables.py
rm plot_helper.py
rm streamlit_dashboard.py

# Obsolete queries (replaced by query builder)
rm query_betmgm_total_progression.sql
rm query_with_closing_total.sql
rm query_all_games_with_closing.sql

# One-time export scripts (optional - can archive)
rm export_table_samples.py
rm export_distinct_values.py

# Generated outputs
rm betmgm_total_line_progression.png
rm *.csv  # If any test CSVs exist
```

## Step 6: Update Imports (if any external scripts)

If you have any external scripts that import from the old structure, update them:
- `import plot_helper` → `from dashboard import plotting`
- `from streamlit_dashboard import ...` → `from dashboard.app import ...`

## Verification Checklist

- [ ] Dashboard runs: `streamlit run dashboard/app.py`
- [ ] Schema generation works: `python scripts/generate_schema.py`
- [ ] Query builder works: Test with Python script
- [ ] All obsolete files removed
- [ ] Documentation updated

