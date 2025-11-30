"""Script to generate schema documentation from BigQuery."""
from core.bigquery_client import get_client
from core.schema_context import get_context_for_agent
from config.datasets import get_target_datasets
import os

def generate_schema_markdown(output_file="docs/datasets_tables.md"):
    """Generate markdown documentation of all tables."""
    client = get_client()
    
    # Create docs directory if it doesn't exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    markdown_content = "# BigQuery Datasets and Tables\n\n"
    markdown_content += f"**Project:** `{client.project}`\n\n"
    markdown_content += "**Note:** This project works exclusively with three datasets: `cbb_2025`, `espn`, and `markets`.\n\n"
    markdown_content += "---\n\n"
    
    for dataset_id in get_target_datasets():
        try:
            tables = list(client.list_tables(dataset_id))
            dataset_ref = client.get_dataset(dataset_id)
            
            markdown_content += f"## Dataset: `{dataset_id}`\n\n"
            
            if dataset_ref.description:
                markdown_content += f"**Description:** {dataset_ref.description}\n\n"
            if dataset_ref.location:
                markdown_content += f"**Location:** {dataset_ref.location}\n\n"
            
            if not tables:
                markdown_content += "No tables found in this dataset.\n\n"
            else:
                markdown_content += f"**Tables ({len(tables)}):**\n\n"
                
                for table in tables:
                    table_ref = client.get_table(f"{client.project}.{dataset_id}.{table.table_id}")
                    
                    markdown_content += f"- **`{table.table_id}`**"
                    
                    if table_ref.description:
                        markdown_content += f"\n  - Description: {table_ref.description}"
                    
                    if table_ref.num_rows:
                        markdown_content += f"\n  - Rows: {table_ref.num_rows:,}"
                    
                    if table_ref.num_bytes:
                        size_mb = table_ref.num_bytes / (1024 * 1024)
                        markdown_content += f"\n  - Size: {size_mb:.2f} MB"
                    
                    # Add all columns
                    if table_ref.schema:
                        markdown_content += f"\n  - Columns ({len(table_ref.schema)}):"
                        for field in table_ref.schema:
                            field_type = field.field_type
                            if field.mode == "REPEATED":
                                field_type = f"ARRAY<{field_type}>"
                            if field.mode == "NULLABLE":
                                field_type = f"{field_type} (nullable)"
                            markdown_content += f"\n    - `{field.name}` ({field_type})"
                    
                    markdown_content += "\n"
                
                markdown_content += "\n"
            
            markdown_content += "---\n\n"
            
        except Exception as e:
            print(f"Error processing dataset {dataset_id}: {e}")
            continue
    
    # Write to file
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(markdown_content)
    
    print(f"[SUCCESS] Markdown file created: {output_file}")

if __name__ == "__main__":
    generate_schema_markdown()

