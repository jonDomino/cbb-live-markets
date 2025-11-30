"""Data caching utilities for BigQuery results."""
import json
import os
from pathlib import Path
from datetime import datetime, timezone, timedelta
import pandas as pd
import pytz

# Cache directory
CACHE_DIR = Path("data/cache")
CACHE_FILE = CACHE_DIR / "bq_data_cache.json"
CACHE_METADATA_FILE = CACHE_DIR / "cache_metadata.json"

# PST timezone
PST = pytz.timezone('America/Los_Angeles')

def _get_today_2am_pst():
    """Get today's 2am PST datetime."""
    now_pst = datetime.now(PST)
    today_2am_pst = PST.localize(datetime(now_pst.year, now_pst.month, now_pst.day, 2, 0, 0))
    return today_2am_pst

def should_auto_refresh():
    """
    Check if data should be auto-refreshed (once per day at 2am PST).
    Returns True if cache doesn't exist or needs to be refreshed (after 2am PST and last refresh was before today's 2am PST).
    """
    if not CACHE_FILE.exists() or not CACHE_METADATA_FILE.exists():
        return True
    
    try:
        with open(CACHE_METADATA_FILE, 'r') as f:
            metadata = json.load(f)
        
        last_refresh_str = metadata.get('last_refresh')
        if not last_refresh_str:
            return True
        
        # Parse last refresh time (assuming UTC)
        last_refresh = datetime.fromisoformat(last_refresh_str.replace('Z', '+00:00'))
        last_refresh_pst = last_refresh.astimezone(PST)
        
        # Get today's 2am PST
        now_pst = datetime.now(PST)
        today_2am_pst = _get_today_2am_pst()
        
        # If we're past 2am PST today and last refresh was before today's 2am PST, refresh
        # This ensures we refresh once per day after 2am PST
        if now_pst >= today_2am_pst:
            if last_refresh_pst < today_2am_pst:
                return True
        
        # If we're before 2am PST today, check if last refresh was before yesterday's 2am PST
        # (to handle edge case of loading late at night)
        if now_pst < today_2am_pst:
            yesterday_2am_pst = today_2am_pst - timedelta(days=1)
            if last_refresh_pst < yesterday_2am_pst:
                return True
        
        return False
    except Exception:
        # If there's any error reading metadata, refresh
        return True

def save_cache(df):
    """Save DataFrame to cache."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    
    # Save DataFrame as JSON
    df_json = df.to_json(orient='records', date_format='iso')
    
    with open(CACHE_FILE, 'w') as f:
        json.dump(df_json, f)
    
    # Save metadata
    metadata = {
        'last_refresh': datetime.now(timezone.utc).isoformat(),
        'row_count': len(df),
        'columns': list(df.columns)
    }
    
    with open(CACHE_METADATA_FILE, 'w') as f:
        json.dump(metadata, f, indent=2)

def load_cache():
    """
    Load DataFrame from cache.
    Returns DataFrame if cache exists, None otherwise.
    """
    if not CACHE_FILE.exists():
        return None
    
    try:
        with open(CACHE_FILE, 'r') as f:
            df_json = json.load(f)
        
        df = pd.read_json(df_json, orient='records')
        
        # Convert date columns back to datetime
        date_cols = ['eventStart', 'line_update_time', 'closing_time']
        for col in date_cols:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col])
        
        return df
    except Exception as e:
        # If there's any error loading cache, return None
        print(f"Error loading cache: {e}")
        return None

def get_cache_info():
    """Get information about the cached data."""
    if not CACHE_METADATA_FILE.exists():
        return None
    
    try:
        with open(CACHE_METADATA_FILE, 'r') as f:
            metadata = json.load(f)
        
        last_refresh_str = metadata.get('last_refresh')
        if last_refresh_str:
            last_refresh = datetime.fromisoformat(last_refresh_str.replace('Z', '+00:00'))
            last_refresh_pst = last_refresh.astimezone(PST)
            return {
                'last_refresh': last_refresh_pst,
                'row_count': metadata.get('row_count', 0),
                'columns': metadata.get('columns', [])
            }
    except Exception:
        pass
    
    return None

def clear_cache():
    """Clear the cache files."""
    if CACHE_FILE.exists():
        os.remove(CACHE_FILE)
    if CACHE_METADATA_FILE.exists():
        os.remove(CACHE_METADATA_FILE)

