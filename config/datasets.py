"""Configuration for BigQuery datasets."""

# Target datasets for this project
TARGET_DATASETS = ["cbb_2025", "espn", "markets"]

# Project ID
PROJECT_ID = "meatloaf-427522"

def get_project_id():
    """Get the BigQuery project ID."""
    return PROJECT_ID

def get_target_datasets():
    """Get the list of target datasets."""
    return TARGET_DATASETS

def get_full_table_name(dataset, table):
    """Get fully qualified table name."""
    return f"{PROJECT_ID}.{dataset}.{table}"

