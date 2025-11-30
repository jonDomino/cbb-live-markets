# CBB Total Line Progression Dashboard

A Streamlit dashboard for visualizing BetMGM live total line progressions compared to Unabated closing pregame totals.

## Features

- **Multiple Game Viewing**: View all qualifying games (10+ live line updates with closing totals)
- **Filters**:
  - Date range filtering
  - Team filtering (away or home)
  - Closing total range slider
  - Minimum number of line updates
  - Maximum games to display
- **Visualizations**:
  - Live total line progression (blue line)
  - Closing pregame total from Unabated (red dashed line)
  - Color-coded shading:
    - Light red: Live line above closing total
    - Light green: Live line below closing total
  - Percentage statistics showing % above/below closing

## Requirements

- Python 3.7+
- streamlit
- pandas
- matplotlib
- google-cloud-bigquery
- google-auth

## Running the Dashboard

```bash
streamlit run streamlit_dashboard.py
```

The dashboard will:
1. Load all qualifying games data from BigQuery (cached for 1 hour)
2. Display filters in the sidebar
3. Show plots in a 2-column grid layout
4. Update in real-time based on filter selections

## Files

- `streamlit_dashboard.py` - Main Streamlit application
- `plot_helper.py` - Helper function for creating individual game plots
- `query_all_games_with_closing.sql` - SQL query to fetch all qualifying games
- `meatloaf.json` - BigQuery service account credentials

## Data Requirements

Games are included if they have:
- At least 10 BetMGM live total line updates
- A non-null closing pregame total from Unabated

