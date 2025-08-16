"""
Core analysis functions for customer intervention agent.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta


def calculate_churn_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate enhanced churn risk score based on multiple factors.
    
    Args:
        df: DataFrame with customer data
        
    Returns:
        DataFrame with enhanced churn risk scores
    """
    df_enhanced = df.copy()
    
    # Initialize risk score
    df_enhanced['enhanced_churn_risk'] = 0.0
    
    # Factor 1: Login activity (higher weight)
    if 'days_since_login' in df_enhanced.columns:
        login_risk = np.where(
            df_enhanced['days_since_login'] > 30, 0.4,
            np.where(df_enhanced['days_since_login'] > 7, 0.2, 0.0)
        )
        df_enhanced['enhanced_churn_risk'] += login_risk
    
    # Factor 2: Feature usage decline
    if 'usage_intensity' in df_enhanced.columns:
        usage_risk = np.where(
            df_enhanced['usage_intensity'] < 0.1, 0.3,
            np.where(df_enhanced['usage_intensity'] < 0.5, 0.1, 0.0)
        )
        df_enhanced['enhanced_churn_risk'] += usage_risk
    
    # Factor 3: Support tickets (high tickets might indicate dissatisfaction)
    if 'support_tickets' in df_enhanced.columns:
        support_risk = np.where(
            df_enhanced['support_tickets'] > 5, 0.2,
            np.where(df_enhanced['support_tickets'] > 2, 0.1, 0.0)
        )
        df_enhanced['enhanced_churn_risk'] += support_risk
    
    # Factor 4: NPS score
    if 'nps_score' in df_enhanced.columns:
        nps_risk = np.where(
            df_enhanced['nps_score'] < 4, 0.2,
            np.where(df_enhanced['nps_score'] < 7, 0.1, 0.0)
        )
        df_enhanced['enhanced_churn_risk'] += nps_risk
    
    # Factor 5: Plan downgrade risk
    if 'plan' in df_enhanced.columns:
        plan_risk = np.where(
            df_enhanced['plan'] == 'Basic', 0.1, 0.0
        )
        df_enhanced['enhanced_churn_risk'] += plan_risk
    
    # Cap risk score at 1.0
    df_enhanced['enhanced_churn_risk'] = np.minimum(df_enhanced['enhanced_churn_risk'], 1.0)
    
    return df_enhanced


def identify_intervention_candidates(df: pd.DataFrame, 
                                  churn_threshold: float = 0.7,
                                  health_threshold: float = 50) -> pd.DataFrame:
    """
    Identify customers who need interventions.
    
    Args:
        df: DataFrame with customer data
        churn_threshold: Churn risk threshold for intervention
        health_threshold: Health score threshold for intervention
        
    Returns:
        DataFrame with intervention candidates marked
    """
    df_intervention = df.copy()
    
    # Mark intervention candidates
    df_intervention['needs_intervention'] = (
        (df_intervention.get('enhanced_churn_risk', 0) > churn_threshold) |
        (df_intervention.get('health_score', 100) < health_threshold) |
        (df_intervention.get('days_since_login', 0) > 30)
    )
    
    # Calculate intervention priority score
    df_intervention['intervention_priority'] = 0.0
    
    # Priority based on churn risk
    if 'enhanced_churn_risk' in df_intervention.columns:
        df_intervention['intervention_priority'] += df_intervention['enhanced_churn_risk'] * 0.4
    
    # Priority based on health score
    if 'health_score' in df_intervention.columns:
        health_priority = (100 - df_intervention['health_score']) / 100
        df_intervention['intervention_priority'] += health_priority * 0.3
    
    # Priority based on MRR (higher MRR customers get higher priority)
    if 'mrr' in df_intervention.columns:
        mrr_priority = df_intervention['mrr'] / df_intervention['mrr'].max()
        df_intervention['intervention_priority'] += mrr_priority * 0.3
    
    # Cap priority score at 1.0
    df_intervention['intervention_priority'] = np.minimum(df_intervention['intervention_priority'], 1.0)
    
    return df_intervention


def recommend_interventions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Recommend specific interventions for each customer.
    
    Args:
        df: DataFrame with customer data and intervention needs
        
    Returns:
        DataFrame with intervention recommendations
    """
    df_recommendations = df.copy()
    
    # Initialize intervention recommendations
    df_recommendations['recommended_intervention'] = 'None'
    df_recommendations['intervention_urgency'] = 'Low'
    
    # Apply intervention logic
    for idx, row in df_recommendations.iterrows():
        if not row.get('needs_intervention', False):
            continue
            
        # Determine intervention type based on customer characteristics
        if row.get('days_since_login', 0) > 30:
            df_recommendations.at[idx, 'recommended_intervention'] = 'Re-engagement Campaign'
            df_recommendations.at[idx, 'intervention_urgency'] = 'High'
            
        elif row.get('enhanced_churn_risk', 0) > 0.8:
            df_recommendations.at[idx, 'recommended_intervention'] = 'Account Review Call'
            df_recommendations.at[idx, 'intervention_urgency'] = 'High'
            
        elif row.get('health_score', 100) < 40:
            df_recommendations.at[idx, 'recommended_intervention'] = 'Success Plan Review'
            df_recommendations.at[idx, 'intervention_urgency'] = 'Medium'
            
        elif row.get('support_tickets', 0) > 3:
            df_recommendations.at[idx, 'recommended_intervention'] = 'Support Follow-up'
            df_recommendations.at[idx, 'intervention_urgency'] = 'Medium'
            
        elif row.get('nps_score', 5) < 6:
            df_recommendations.at[idx, 'recommended_intervention'] = 'Feedback Collection'
            df_recommendations.at[idx, 'intervention_urgency'] = 'Low'
            
        else:
            df_recommendations.at[idx, 'recommended_intervention'] = 'Proactive Check-in'
            df_recommendations.at[idx, 'intervention_urgency'] = 'Low'
    
    return df_recommendations


def calculate_customer_lifetime_value(df: pd.DataFrame, 
                                   months: int = 12) -> pd.DataFrame:
    """
    Calculate customer lifetime value based on MRR and churn risk.
    
    Args:
        df: DataFrame with customer data
        months: Number of months to project
        
    Returns:
        DataFrame with CLV calculations
    """
    df_clv = df.copy()
    
    if 'mrr' in df_clv.columns and 'enhanced_churn_risk' in df_clv.columns:
        # Simple CLV calculation: MRR * (1 - churn_risk) * months
        df_clv['clv_12_months'] = (
            df_clv['mrr'] * 
            (1 - df_clv['enhanced_churn_risk']) * 
            months
        )
        
        # CLV with discount rate (assuming 10% annual discount)
        discount_rate = 0.10 / 12  # Monthly discount rate
        df_clv['clv_discounted'] = df_clv['mrr'] * (
            (1 - np.exp(-discount_rate * months)) / discount_rate
        ) * (1 - df_clv['enhanced_churn_risk'])
    
    return df_clv


def generate_customer_segments(df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate customer segments based on behavior and characteristics.
    
    Args:
        df: DataFrame with customer data
        
    Returns:
        DataFrame with customer segments
    """
    df_segmented = df.copy()
    
    # Initialize segment column
    df_segmented['customer_segment'] = 'Standard'
    
    # High-value customers
    if 'mrr' in df_segmented.columns:
        mrr_threshold = df_segmented['mrr'].quantile(0.8)
        high_value_mask = df_segmented['mrr'] >= mrr_threshold
        df_segmented.loc[high_value_mask, 'customer_segment'] = 'High-Value'
    
    # At-risk customers
    if 'enhanced_churn_risk' in df_segmented.columns:
        at_risk_mask = df_segmented['enhanced_churn_risk'] > 0.7
        df_segmented.loc[at_risk_mask, 'customer_segment'] = 'At-Risk'
    
    # Power users
    if 'total_feature_usage' in df_segmented.columns:
        usage_threshold = df_segmented['total_feature_usage'].quantile(0.8)
        power_user_mask = df_segmented['total_feature_usage'] >= usage_threshold
        df_segmented.loc[power_user_mask, 'customer_segment'] = 'Power User'
    
    # New customers
    if 'tenure_days' in df_segmented.columns:
        new_customer_mask = df_segmented['tenure_days'] <= 30
        df_segmented.loc[new_customer_mask, 'customer_segment'] = 'New Customer'
    
    # Inactive customers
    if 'days_since_login' in df_segmented.columns:
        inactive_mask = df_segmented['days_since_login'] > 60
        df_segmented.loc[inactive_mask, 'customer_segment'] = 'Inactive'
    
    return df_segmented


def calculate_retention_metrics(df: pd.DataFrame) -> Dict:
    """
    Calculate customer retention metrics.
    
    Args:
        df: DataFrame with customer data
        
    Returns:
        Dictionary with retention metrics
    """
    metrics = {}
    
    # Overall retention rate
    if 'is_active' in df.columns:
        total_customers = len(df)
        active_customers = df['is_active'].sum()
        metrics['retention_rate'] = (active_customers / total_customers) * 100
    
    # Retention by plan
    if 'plan' in df.columns and 'is_active' in df.columns:
        plan_retention = df.groupby('plan')['is_active'].agg(['count', 'sum'])
        plan_retention['retention_rate'] = (plan_retention['sum'] / plan_retention['count']) * 100
        metrics['retention_by_plan'] = plan_retention.to_dict()
    
    # Average customer lifetime
    if 'tenure_days' in df.columns:
        metrics['avg_customer_lifetime_days'] = df['tenure_days'].mean()
    
    # Churn rate
    if 'enhanced_churn_risk' in df.columns:
        metrics['avg_churn_risk'] = df['enhanced_churn_risk'].mean()
        metrics['high_risk_customers'] = (df['enhanced_churn_risk'] > 0.7).sum()
    
    return metrics
