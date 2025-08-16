"""
Data loading and validation functions for customer intervention agent.
"""

import pandas as pd
import json
from pathlib import Path
from typing import Union, Dict, List, Optional


def load_csv_data(file_path: Union[str, Path]) -> pd.DataFrame:
    """
    Load customer data from CSV file.
    
    Args:
        file_path: Path to the CSV file
        
    Returns:
        DataFrame with customer data
        
    Raises:
        FileNotFoundError: If file doesn't exist
        pd.errors.EmptyDataError: If file is empty
    """
    try:
        df = pd.read_csv(file_path)
        if df.empty:
            raise pd.errors.EmptyDataError("CSV file is empty")
        return df
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except Exception as e:
        raise Exception(f"Error loading CSV: {e}")


def load_json_data(file_path: Union[str, Path]) -> Dict:
    """
    Load customer data from JSON file.
    
    Args:
        file_path: Path to the JSON file
        
    Returns:
        Dictionary with customer data
        
    Raises:
        FileNotFoundError: If file doesn't exist
        json.JSONDecodeError: If JSON is invalid
    """
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: {file_path}")
    except json.JSONDecodeError as e:
        raise json.JSONDecodeError(f"Invalid JSON: {e}", e.doc, e.pos)


def validate_customer_data(df: pd.DataFrame) -> Dict[str, List[str]]:
    """
    Validate customer data for required fields and data types.
    
    Args:
        df: DataFrame with customer data
        
    Returns:
        Dictionary with validation results (errors and warnings)
    """
    errors = []
    warnings = []
    
    # Required fields
    required_fields = ['id', 'name', 'email', 'company', 'plan', 'mrr', 'signup_date']
    missing_fields = [field for field in required_fields if field not in df.columns]
    
    if missing_fields:
        errors.append(f"Missing required fields: {missing_fields}")
    
    # Data type checks
    if 'id' in df.columns and not pd.api.types.is_numeric_dtype(df['id']):
        warnings.append("ID field should be numeric")
    
    if 'mrr' in df.columns and not pd.api.types.is_numeric_dtype(df['mrr']):
        errors.append("MRR field should be numeric")
    
    if 'churn_risk' in df.columns and not pd.api.types.is_numeric_dtype(df['churn_risk']):
        errors.append("Churn risk field should be numeric")
    
    # Value range checks
    if 'churn_risk' in df.columns:
        if df['churn_risk'].min() < 0 or df['churn_risk'].max() > 1:
            errors.append("Churn risk should be between 0 and 1")
    
    if 'health_score' in df.columns:
        if df['health_score'].min() < 0 or df['health_score'].max() > 100:
            warnings.append("Health score should be between 0 and 100")
    
    return {
        'errors': errors,
        'warnings': warnings,
        'is_valid': len(errors) == 0
    }


def get_data_summary(df: pd.DataFrame) -> Dict:
    """
    Get summary statistics for customer data.
    
    Args:
        df: DataFrame with customer data
        
    Returns:
        Dictionary with summary statistics
    """
    summary = {
        'total_customers': len(df),
        'active_customers': df.get('is_active', pd.Series()).sum() if 'is_active' in df.columns else None,
        'total_mrr': df.get('mrr', pd.Series()).sum() if 'mrr' in df.columns else None,
        'avg_churn_risk': df.get('churn_risk', pd.Series()).mean() if 'churn_risk' in df.columns else None,
        'avg_health_score': df.get('health_score', pd.Series()).mean() if 'health_score' in df.columns else None,
        'plan_distribution': df.get('plan', pd.Series()).value_counts().to_dict() if 'plan' in df.columns else None
    }
    
    return summary
