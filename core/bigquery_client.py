"""Shared BigQuery client initialization."""
from google.cloud import bigquery
from google.oauth2 import service_account
import os
from pathlib import Path
from config.datasets import get_project_id

def _get_credentials_from_streamlit_secrets():
    """
    Try to get credentials from Streamlit secrets.
    Supports the format with individual fields in [bq_credentials] section.
    
    Returns credentials dict if found, None otherwise.
    """
    try:
        import streamlit as st
        if not hasattr(st, 'secrets'):
            return None
        
        # Check for bq_credentials section
        if 'bq_credentials' not in st.secrets:
            return None
        
        creds = st.secrets['bq_credentials']
        
        # Build credentials dict from individual fields
        if all(key in creds for key in ['type', 'project_id', 'private_key', 'client_email']):
            creds_dict = {
                'type': creds.get('type'),
                'project_id': creds.get('project_id'),
                'private_key_id': creds.get('private_key_id'),
                'private_key': creds.get('private_key'),
                'client_email': creds.get('client_email'),
                'client_id': creds.get('client_id'),
                'auth_uri': creds.get('auth_uri', 'https://accounts.google.com/o/oauth2/auth'),
                'token_uri': creds.get('token_uri', 'https://oauth2.googleapis.com/token'),
                'auth_provider_x509_cert_url': creds.get('auth_provider_x509_cert_url', 'https://www.googleapis.com/oauth2/v1/certs'),
                'client_x509_cert_url': creds.get('client_x509_cert_url'),
            }
            
            # Add universe_domain if present (optional)
            if 'universe_domain' in creds:
                creds_dict['universe_domain'] = creds.get('universe_domain')
            
            # Remove None values
            creds_dict = {k: v for k, v in creds_dict.items() if v is not None}
            return creds_dict
            
    except (ImportError, AttributeError, KeyError):
        # Not in Streamlit environment or secrets not configured
        pass
    except Exception:
        # Any other error - fall back to file
        pass
    
    return None

def get_client(credentials_path=None):
    """
    Initialize and return a BigQuery client.
    
    Tries to get credentials in this order:
    1. Streamlit secrets (if running in Streamlit Cloud) - checks [bq_credentials] section
    2. File path (if provided or default meatloaf.json exists locally)
    
    Parameters:
    - credentials_path: Path to service account JSON file. Defaults to meatloaf.json
    
    Returns:
    - bigquery.Client instance
    """
    creds_dict = None
    
    # First, try Streamlit secrets (for Streamlit Cloud)
    creds_dict = _get_credentials_from_streamlit_secrets()
    
    # If not found, try file (for local development)
    if creds_dict is None:
        if credentials_path is None:
            credentials_path = "meatloaf.json"
        
        if not os.path.exists(credentials_path):
            raise FileNotFoundError(
                f"Credentials file not found: {credentials_path}. "
                "Either set up Streamlit secrets (for cloud) or provide meatloaf.json (for local dev)."
            )
        
        # Load from file
        credentials = service_account.Credentials.from_service_account_file(
            credentials_path,
            scopes=["https://www.googleapis.com/auth/bigquery"],
        )
    else:
        # Create credentials from dict (from Streamlit secrets)
        credentials = service_account.Credentials.from_service_account_info(
            creds_dict,
            scopes=["https://www.googleapis.com/auth/bigquery"],
        )
    
    return bigquery.Client(
        credentials=credentials,
        project=credentials.project_id or get_project_id()
    )
