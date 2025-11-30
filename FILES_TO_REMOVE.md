# Files to Remove After Migration

## ⚠️ Remove After Testing New Structure

These files are obsolete and can be safely removed once you've verified the new structure works:

### Obsolete Scripts
- ✅ `plot_betmgm_total_progression.py` → Replaced by `dashboard/app.py`
- ✅ `run_betmgm_query.py` → Replaced by `dashboard/app.py`
- ✅ `list_datasets_tables.py` → Replaced by `scripts/generate_schema.py`
- ✅ `plot_helper.py` → Moved to `dashboard/plotting.py`
- ✅ `streamlit_dashboard.py` → Moved to `dashboard/app.py`

### Obsolete SQL Queries
- ✅ `query_betmgm_total_progression.sql` → Replaced by `core/market_queries.py`
- ✅ `query_with_closing_total.sql` → Replaced by `core/market_queries.py`
- ✅ `query_all_games_with_closing.sql` → Replaced by `core/market_queries.py`

### One-time Export Scripts (Optional)
- ⚠️ `export_table_samples.py` → One-time script, can archive
- ⚠️ `export_distinct_values.py` → One-time script, can archive

### Generated Outputs
- ✅ `betmgm_total_line_progression.png` → Generated file, can remove

## How to Remove

After testing the new structure works:

```powershell
# Remove obsolete scripts
Remove-Item plot_betmgm_total_progression.py
Remove-Item run_betmgm_query.py
Remove-Item list_datasets_tables.py
Remove-Item plot_helper.py
Remove-Item streamlit_dashboard.py

# Remove obsolete queries
Remove-Item query_betmgm_total_progression.sql
Remove-Item query_with_closing_total.sql
Remove-Item query_all_games_with_closing.sql

# Remove generated outputs
Remove-Item betmgm_total_line_progression.png

# Optional: Archive one-time scripts
New-Item -ItemType Directory -Path archive -Force | Out-Null
Move-Item export_table_samples.py archive/
Move-Item export_distinct_values.py archive/
```

## Files to Keep

- ✅ `meatloaf.json` - Credentials (required)
- ✅ `table_samples/` - Reference data (move to `data/table_samples/`)
- ✅ `datasets_tables.md` - Documentation (move to `docs/datasets_tables.md`)
- ✅ `README_DASHBOARD.md` - Can merge into main README or keep

