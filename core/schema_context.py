"""Utilities for retrieving BigQuery schema and context information."""
from google.cloud import bigquery
from core.bigquery_client import get_client
from config.datasets import get_target_datasets, get_full_table_name

def get_table_schema(dataset, table, client=None):
    """
    Get schema information for a specific table.
    
    Parameters:
    - dataset: Dataset name
    - table: Table name
    - client: BigQuery client (optional, will create if not provided)
    
    Returns:
    - Table object with schema information
    """
    if client is None:
        client = get_client()
    
    table_ref = get_full_table_name(dataset, table)
    return client.get_table(table_ref)

def get_table_columns(dataset, table, client=None):
    """
    Get list of columns with their types for a table.
    
    Parameters:
    - dataset: Dataset name
    - table: Table name
    - client: BigQuery client (optional)
    
    Returns:
    - List of dicts with 'name' and 'field_type' keys
    """
    table_obj = get_table_schema(dataset, table, client)
    return [
        {
            'name': field.name,
            'type': field.field_type,
            'mode': field.mode,
            'description': field.description
        }
        for field in table_obj.schema
    ]

def get_dataset_tables(dataset, client=None):
    """
    Get all tables in a dataset.
    
    Parameters:
    - dataset: Dataset name
    - client: BigQuery client (optional)
    
    Returns:
    - List of table objects
    """
    if client is None:
        client = get_client()
    
    return list(client.list_tables(dataset))

def get_context_for_agent(dataset=None, table=None, client=None):
    """
    Get context information for agent queries.
    Returns schema information in a format useful for query generation.
    
    Parameters:
    - dataset: Specific dataset (optional, if None returns all target datasets)
    - table: Specific table (optional)
    - client: BigQuery client (optional)
    
    Returns:
    - Dict with schema information
    """
    if client is None:
        client = get_client()
    
    datasets_to_query = [dataset] if dataset else get_target_datasets()
    context = {}
    
    for ds in datasets_to_query:
        if ds not in get_target_datasets():
            continue
            
        context[ds] = {}
        tables = get_dataset_tables(ds, client)
        
        for table_obj in tables:
            table_name = table_obj.table_id
            if table and table_name != table:
                continue
                
            columns = get_table_columns(ds, table_name, client)
            table_info = get_table_schema(ds, table_name, client)
            
            context[ds][table_name] = {
                'columns': columns,
                'num_rows': table_info.num_rows,
                'num_bytes': table_info.num_bytes,
                'description': table_info.description
            }
    
    return context

def format_schema_for_prompt(dataset, table, client=None):
    """
    Format schema information as a string for use in prompts.
    
    Parameters:
    - dataset: Dataset name
    - table: Table name
    - client: BigQuery client (optional)
    
    Returns:
    - Formatted string with schema information
    """
    columns = get_table_columns(dataset, table, client)
    table_info = get_table_schema(dataset, table, client)
    
    lines = [f"Table: {dataset}.{table}"]
    if table_info.description:
        lines.append(f"Description: {table_info.description}")
    lines.append(f"Rows: {table_info.num_rows:,}")
    lines.append(f"Columns ({len(columns)}):")
    
    for col in columns:
        mode_str = f" ({col['mode']})" if col['mode'] else ""
        desc_str = f" - {col['description']}" if col.get('description') else ""
        lines.append(f"  - {col['name']}: {col['type']}{mode_str}{desc_str}")
    
    return "\n".join(lines)

