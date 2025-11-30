"""Streamlit dashboard for viewing total line progressions with filters."""
import sys
from pathlib import Path

# Add project root to Python path before any other imports
# This ensures modules can be imported regardless of where Streamlit runs from
project_root = Path(__file__).parent.parent.resolve()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from core.bigquery_client import get_client
from core.market_queries import build_complete_market_query
from config.books import get_live_book, get_pregame_book
from dashboard import plotting
from core.data_cache import load_cache, save_cache, get_cache_info, should_auto_refresh, clear_cache
from datetime import datetime
import pytz

# Page config
st.set_page_config(page_title="CBB Total Line Progression", layout="wide")

# Initialize BigQuery client
@st.cache_resource
def init_bigquery_client():
    """Initialize and cache BigQuery client."""
    return get_client()

def load_all_games_data(force_refresh=False):
    """
    Load all qualifying games data from BigQuery or cache.
    
    Parameters:
    - force_refresh: If True, force refresh from BigQuery. Otherwise use cache if available.
    
    Returns:
    - DataFrame with game data
    """
    # Check if we should auto-refresh (once per day at 2am PST)
    auto_refresh_needed = should_auto_refresh()
    
    # Try to load from cache first (unless forced refresh or auto-refresh needed)
    if not force_refresh and not auto_refresh_needed:
        cached_df = load_cache()
        if cached_df is not None and len(cached_df) > 0:
            cache_info = get_cache_info()
            if cache_info:
                last_refresh = cache_info['last_refresh']
                st.info(f"📦 Using cached data (last refreshed: {last_refresh.strftime('%Y-%m-%d %I:%M %p PST')})")
                return cached_df
    
    # Load from BigQuery
    client = init_bigquery_client()
    query = build_complete_market_query()
    
    st.info("🔄 Loading fresh data from BigQuery...")
    df = client.query(query).to_dataframe()
    
    # Save to cache
    save_cache(df)
    
    cache_info = get_cache_info()
    if cache_info:
        last_refresh = cache_info['last_refresh']
        st.success(f"✅ Loaded {len(df):,} records from {df['eventId'].nunique()} games. Data cached until next refresh at 2am PST.")
    
    return df

def get_unique_games_with_updates(df):
    """Get unique games with num_updates calculated from data."""
    unique_games = df.groupby('eventId').first()
    updates_per_game = df.groupby('eventId').size()
    unique_games['num_updates'] = unique_games.index.map(updates_per_game).fillna(0)
    return unique_games

# Main app
st.title("🏀 CBB Total Line Progression Dashboard")
st.markdown(f"**{get_live_book()} Live Totals vs {get_pregame_book()} Closing Pregame Totals**")

# Refresh button and cache status
col_refresh, col_status = st.columns([1, 3])
with col_refresh:
    refresh_button = st.button("🔄 Refresh from BigQuery", type="primary", use_container_width=True)
    
with col_status:
    cache_info = get_cache_info()
    if cache_info:
        last_refresh = cache_info['last_refresh']
        st.caption(f"📦 Cache: {cache_info['row_count']:,} records | Last refresh: {last_refresh.strftime('%Y-%m-%d %I:%M %p PST')}")
    else:
        st.caption("📦 No cache available - will load from BigQuery")

# Load data (use cache by default, refresh if button clicked or auto-refresh needed)
# Auto-refresh is handled inside load_all_games_data()
df = load_all_games_data(force_refresh=refresh_button)

if len(df) == 0:
    st.error("No data found. Please check your query.")
    st.stop()

# Convert date column
date_col = 'eventStart'
if date_col in df.columns:
    df[date_col] = pd.to_datetime(df[date_col])

# Create summary statistics for filters
unique_games = get_unique_games_with_updates(df)
total_games = len(unique_games)

# Filters sidebar
st.sidebar.header("Filters")

# Date filter
if date_col in df.columns:
    min_date = df[date_col].min().date()
    max_date = df[date_col].max().date()
    
    date_range = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        df = df[(df[date_col].dt.date >= start_date) & (df[date_col].dt.date <= end_date)]

# Team filter - update unique_games after date filter
unique_games = get_unique_games_with_updates(df)
all_teams = sorted(set(unique_games['awayTeamName'].unique()) | set(unique_games['homeTeamName'].unique()))
# Set default team to "Cal Poly SLO" if available
default_team = ["Cal Poly SLO"] if "Cal Poly SLO" in all_teams else []
selected_teams = st.sidebar.multiselect(
    "Filter by Team (Away or Home)",
    options=all_teams,
    default=default_team
)

if selected_teams:
    df = df[
        (df['awayTeamName'].isin(selected_teams)) | 
        (df['homeTeamName'].isin(selected_teams))
    ]

# Update unique_games after team filter
unique_games = get_unique_games_with_updates(df)

# Closing total range filter
if 'closing_pregame_total' in unique_games.columns:
    closing_totals = unique_games['closing_pregame_total'].dropna()
    if len(closing_totals) > 0:
        min_total = float(closing_totals.min())
        max_total = float(closing_totals.max())
        
        total_range = st.sidebar.slider(
            "Closing Total Range",
            min_value=int(min_total),
            max_value=int(max_total),
            value=(int(min_total), int(max_total)),
            step=1
        )
        
        # Filter by closing total at the game level
        qualifying_event_ids = unique_games[
            (unique_games['closing_pregame_total'] >= total_range[0]) & 
            (unique_games['closing_pregame_total'] <= total_range[1])
        ].index
        
        df = df[df['eventId'].isin(qualifying_event_ids)]
        unique_games = get_unique_games_with_updates(df)

# Number of updates filter
if len(unique_games) > 0 and unique_games['num_updates'].max() > 0:
    min_updates = int(unique_games['num_updates'].min())
    max_updates = int(unique_games['num_updates'].max())
    
    updates_range = st.sidebar.slider(
        "Minimum Number of Line Updates",
        min_value=min_updates,
        max_value=max_updates,
        value=max(10, min_updates),
        step=1
    )
    
    games_with_enough_updates = unique_games[unique_games['num_updates'] >= updates_range].index.unique()
    df = df[df['eventId'].isin(games_with_enough_updates)]
    unique_games = get_unique_games_with_updates(df)

# Display filtered summary
filtered_games = get_unique_games_with_updates(df)
num_filtered_games = len(filtered_games)

st.sidebar.markdown("---")
st.sidebar.metric("Games Matching Filters", num_filtered_games)

# Main content
if num_filtered_games == 0:
    st.warning("No games match the selected filters. Please adjust your filters.")
    st.stop()

# Limit display to avoid too many plots
max_games_to_display = st.sidebar.slider(
    "Max Games to Display",
    min_value=1,
    max_value=min(50, num_filtered_games),
    value=min(20, num_filtered_games),
    step=1
)

# Sort games (by date, then by event ID)
filtered_games_with_id = filtered_games.reset_index()
filtered_games_sorted = filtered_games_with_id.sort_values(['eventStart', 'eventId'], ascending=False).head(max_games_to_display)
event_ids_to_display = filtered_games_sorted['eventId'].tolist()
df_display = df[df['eventId'].isin(event_ids_to_display)]

# Display metrics
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Games Displayed", len(event_ids_to_display))
with col2:
    st.metric("Total Records", len(df_display))
with col3:
    avg_updates = df_display.groupby('eventId').size().mean()
    st.metric("Avg Updates/Game", f"{avg_updates:.1f}")
with col4:
    if 'closing_pregame_total' in df_display.columns:
        avg_closing = df_display.groupby('eventId')['closing_pregame_total'].first().mean()
        st.metric("Avg Closing Total", f"{avg_closing:.1f}")

st.markdown("---")

# Display plots in grid
num_cols = 2

for idx, event_id in enumerate(event_ids_to_display):
    game_data = df_display[df_display['eventId'] == event_id].copy()
    
    if len(game_data) == 0:
        continue
    
    game_info = game_data.iloc[0]
    away_team = game_info['awayTeamName']
    home_team = game_info['homeTeamName']
    closing_total = game_info.get('closing_pregame_total', None)
    event_start = game_info.get('eventStart', 'N/A')
    
    # Determine column position
    col_idx = idx % num_cols
    
    # Create columns for grid layout
    if col_idx == 0:
        cols = st.columns(num_cols)
    
    with cols[col_idx]:
        # Create plot
        fig = plotting.create_game_plot(
            game_data,
            event_id,
            away_team,
            home_team,
            closing_total
        )
        
        st.pyplot(fig)
        plt.close(fig)  # Close to free memory
        
        # Add some spacing
        st.markdown(" ")

# Footer
st.markdown("---")
cache_info_footer = get_cache_info()
if cache_info_footer:
    last_refresh = cache_info_footer['last_refresh']
    st.caption(f"Showing {len(event_ids_to_display)} of {num_filtered_games} filtered games. Data from cache (refreshed {last_refresh.strftime('%Y-%m-%d %I:%M %p PST')}). Auto-refreshes daily at 2am PST.")
else:
    st.caption(f"Showing {len(event_ids_to_display)} of {num_filtered_games} filtered games.")
