"""
Data cleaning and transformation utilities for customer intervention agent.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Union, Dict, List, Optional


def clean_customer_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and preprocess customer data.
    
    Args:
        df: Raw customer DataFrame
        
    Returns:
        Cleaned DataFrame
    """
    df_clean = df.copy()
    
    # Remove duplicates
    df_clean = df_clean.drop_duplicates(subset=['id'], keep='first')
    
    # Clean email addresses
    if 'email' in df_clean.columns:
        df_clean['email'] = df_clean['email'].str.lower().str.strip()
    
    # Clean company names
    if 'company' in df_clean.columns:
        df_clean['company'] = df_clean['company'].str.strip()
    
    # Convert dates to datetime and make them timezone-naive
    date_columns = ['signup_date', 'last_login']
    for col in date_columns:
        if col in df_clean.columns:
            df_clean[col] = pd.to_datetime(df_clean[col], errors='coerce')
            # Convert to timezone-naive if timezone-aware
            if df_clean[col].dt.tz is not None:
                df_clean[col] = df_clean[col].dt.tz_localize(None)
    
    # Fill missing values
    df_clean = fill_missing_values(df_clean)
    
    # Create derived features
    df_clean = create_derived_features(df_clean)
    
    return df_clean


def fill_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill missing values with appropriate defaults.
    
    Args:
        df: DataFrame with missing values
        
    Returns:
        DataFrame with filled values
    """
    df_filled = df.copy()
    
    # Fill numeric columns
    numeric_columns = ['mrr', 'health_score', 'churn_risk', 'nps_score', 
                      'support_tickets', 'featureA_usage', 'featureB_usage', 'featureC_usage']
    
    for col in numeric_columns:
        if col in df_filled.columns:
            if col == 'churn_risk':
                df_filled[col] = df_filled[col].fillna(0.5)  # Default to medium risk
            elif col == 'health_score':
                df_filled[col] = df_filled[col].fillna(50)   # Default to medium health
            elif col == 'nps_score':
                df_filled[col] = df_filled[col].fillna(5)    # Default to neutral
            else:
                df_filled[col] = df_filled[col].fillna(0)    # Default to 0
    
    # Fill categorical columns
    if 'plan' in df_filled.columns:
        df_filled['plan'] = df_filled['plan'].fillna('Basic')
    
    if 'is_active' in df_filled.columns:
        df_filled['is_active'] = df_filled['is_active'].fillna(True)
    
    return df_filled


def create_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create new features from existing data.
    
    Args:
        df: DataFrame with base features
        
    Returns:
        DataFrame with additional derived features
    """
    df_enhanced = df.copy()
    
    # Customer tenure (days since signup)
    if 'signup_date' in df_enhanced.columns:
        df_enhanced['tenure_days'] = (pd.Timestamp.now().tz_localize(None) - df_enhanced['signup_date']).dt.days
    
    # Days since last login
    if 'last_login' in df_enhanced.columns:
        df_enhanced['days_since_login'] = (pd.Timestamp.now().tz_localize(None) - df_enhanced['last_login']).dt.days
    
    # Total feature usage
    feature_cols = ['featureA_usage', 'featureB_usage', 'featureC_usage']
    if all(col in df_enhanced.columns for col in feature_cols):
        df_enhanced['total_feature_usage'] = df_enhanced[feature_cols].sum(axis=1)
    
    # Usage intensity (usage per day of tenure)
    if 'tenure_days' in df_enhanced.columns and 'total_feature_usage' in df_enhanced.columns:
        df_enhanced['usage_intensity'] = df_enhanced['total_feature_usage'] / (df_enhanced['tenure_days'] + 1)
    
    # Risk categories
    if 'churn_risk' in df_enhanced.columns:
        df_enhanced['risk_category'] = pd.cut(
            df_enhanced['churn_risk'], 
            bins=[0, 0.3, 0.7, 1.0], 
            labels=['Low', 'Medium', 'High']
        )
    
    # Health categories
    if 'health_score' in df_enhanced.columns:
        df_enhanced['health_category'] = pd.cut(
            df_enhanced['health_score'], 
            bins=[0, 30, 70, 100], 
            labels=['Poor', 'Fair', 'Good']
        )
    
    return df_enhanced


def normalize_features(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    """
    Normalize numeric features to 0-1 range.
    
    Args:
        df: DataFrame with features to normalize
        columns: List of column names to normalize
        
    Returns:
        DataFrame with normalized features
    """
    df_normalized = df.copy()
    
    for col in columns:
        if col in df_normalized.columns and pd.api.types.is_numeric_dtype(df_normalized[col]):
            min_val = df_normalized[col].min()
            max_val = df_normalized[col].max()
            if max_val > min_val:
                df_normalized[f'{col}_normalized'] = (df_normalized[col] - min_val) / (max_val - min_val)
    
    return df_normalized


def remove_outliers(df: pd.DataFrame, columns: List[str], method: str = 'iqr') -> pd.DataFrame:
    """
    Remove outliers from specified columns.
    
    Args:
        df: DataFrame with potential outliers
        columns: List of numeric columns to check for outliers
        method: Method to detect outliers ('iqr' or 'zscore')
        
    Returns:
        DataFrame with outliers removed
    """
    df_clean = df.copy()
    
    for col in columns:
        if col in df_clean.columns and pd.api.types.is_numeric_dtype(df_clean[col]):
            if method == 'iqr':
                Q1 = df_clean[col].quantile(0.25)
                Q3 = df_clean[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                df_clean = df_clean[(df_clean[col] >= lower_bound) & (df_clean[col] <= upper_bound)]
            
            elif method == 'zscore':
                z_scores = np.abs((df_clean[col] - df_clean[col].mean()) / df_clean[col].std())
                df_clean = df_clean[z_scores < 3]
    
    return df_clean
