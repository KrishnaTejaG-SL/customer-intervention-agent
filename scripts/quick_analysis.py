#!/usr/bin/env python3
"""
Quick analysis script for simple or ad-hoc customer analysis tasks.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
from logic.data_loader import load_csv_data, get_data_summary
from logic.data_cleaning import clean_customer_data
from logic.analysis import calculate_churn_risk_score, identify_intervention_candidates


def quick_customer_overview(data_file: str = "data/sample_customers.csv"):
    """
    Quick overview of customer data and key metrics.
    
    Args:
        data_file: Path to customer data file
    """
    print("🔍 QUICK CUSTOMER OVERVIEW")
    print("=" * 40)
    
    try:
        # Load data
        df = load_csv_data(data_file)
        print(f"📊 Loaded {len(df)} customers from {data_file}")
        
        # Get basic summary
        summary = get_data_summary(df)
        print(f"\n📈 Basic Metrics:")
        print(f"   Total Customers: {summary['total_customers']}")
        print(f"   Active Customers: {summary['active_customers']}")
        print(f"   Total MRR: ${summary['total_mrr']:,.2f}")
        print(f"   Avg Churn Risk: {summary['avg_churn_risk']:.2f}")
        print(f"   Avg Health Score: {summary['avg_health_score']:.1f}")
        
        # Plan distribution
        if summary['plan_distribution']:
            print(f"\n📋 Plan Distribution:")
            for plan, count in summary['plan_distribution'].items():
                print(f"   {plan}: {count}")
        
        # Clean and analyze
        print(f"\n🧹 Cleaning and analyzing data...")
        df_clean = clean_customer_data(df)
        df_analyzed = calculate_churn_risk_score(df_clean)
        df_interventions = identify_intervention_candidates(df_analyzed)
        
        # Intervention summary
        intervention_count = df_interventions['needs_intervention'].sum()
        print(f"\n🚨 Intervention Summary:")
        print(f"   Customers Needing Intervention: {intervention_count}")
        print(f"   Intervention Rate: {(intervention_count/len(df_interventions)*100):.1f}%")
        
        # High-risk customers
        high_risk = df_interventions[df_interventions['enhanced_churn_risk'] > 0.8]
        print(f"   High Risk Customers (>80%): {len(high_risk)}")
        
        # Top 5 customers by churn risk
        print(f"\n⚠️  Top 5 Customers by Churn Risk:")
        top_risk = df_interventions.nlargest(5, 'enhanced_churn_risk')[['name', 'company', 'enhanced_churn_risk', 'mrr']]
        for _, customer in top_risk.iterrows():
            print(f"   {customer['name']} ({customer['company']}) - Risk: {customer['enhanced_churn_risk']:.1%}, MRR: ${customer['mrr']:,.2f}")
        
        return df_interventions
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def analyze_specific_customer(data_file: str, customer_name: str):
    """
    Analyze a specific customer in detail.
    
    Args:
        data_file: Path to customer data file
        customer_name: Name of customer to analyze
    """
    print(f"🔍 DETAILED ANALYSIS: {customer_name}")
    print("=" * 50)
    
    try:
        # Load and process data
        df = load_csv_data(data_file)
        df_clean = clean_customer_data(df)
        df_analyzed = calculate_churn_risk_score(df_clean)
        df_interventions = identify_intervention_candidates(df_analyzed)
        
        # Find customer
        customer = df_interventions[df_interventions['name'].str.contains(customer_name, case=False, na=False)]
        
        if customer.empty:
            print(f"❌ Customer '{customer_name}' not found")
            return None
        
        customer = customer.iloc[0]
        
        print(f"📊 Customer Details:")
        print(f"   Name: {customer['name']}")
        print(f"   Company: {customer['company']}")
        print(f"   Plan: {customer['plan']}")
        print(f"   MRR: ${customer['mrr']:,.2f}")
        print(f"   Signup Date: {customer['signup_date']}")
        print(f"   Last Login: {customer['last_login']}")
        
        print(f"\n📈 Metrics:")
        print(f"   Health Score: {customer['health_score']}")
        print(f"   Churn Risk: {customer['churn_risk']:.1%}")
        print(f"   Enhanced Churn Risk: {customer['enhanced_churn_risk']:.1%}")
        print(f"   NPS Score: {customer['nps_score']}")
        print(f"   Support Tickets: {customer['support_tickets']}")
        
        print(f"\n🔧 Derived Features:")
        if 'tenure_days' in customer:
            print(f"   Tenure (Days): {customer['tenure_days']}")
        if 'days_since_login' in customer:
            print(f"   Days Since Login: {customer['days_since_login']}")
        if 'total_feature_usage' in customer:
            print(f"   Total Feature Usage: {customer['total_feature_usage']}")
        if 'usage_intensity' in customer:
            print(f"   Usage Intensity: {customer['usage_intensity']:.2f}")
        
        print(f"\n🚨 Intervention Status:")
        print(f"   Needs Intervention: {'Yes' if customer['needs_intervention'] else 'No'}")
        if 'intervention_priority' in customer:
            print(f"   Priority Score: {customer['intervention_priority']:.1%}")
        
        return customer
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def compare_customer_segments(data_file: str = "data/sample_customers.csv"):
    """
    Compare different customer segments.
    
    Args:
        data_file: Path to customer data file
    """
    print("🔍 CUSTOMER SEGMENT COMPARISON")
    print("=" * 40)
    
    try:
        # Load and process data
        df = load_csv_data(data_file)
        df_clean = clean_customer_data(df)
        df_analyzed = calculate_churn_risk_score(df_clean)
        df_interventions = identify_intervention_candidates(df_analyzed)
        
        # Segment by plan
        print("📊 Analysis by Plan:")
        plan_analysis = df_interventions.groupby('plan').agg({
            'mrr': ['count', 'mean', 'sum'],
            'enhanced_churn_risk': 'mean',
            'health_score': 'mean',
            'needs_intervention': 'sum'
        }).round(2)
        
        print(plan_analysis)
        
        # Segment by company size (assuming larger MRR = larger company)
        print(f"\n🏢 Analysis by Company Size:")
        df_interventions['company_size'] = pd.cut(
            df_interventions['mrr'], 
            bins=[0, 500, 1000, float('inf')], 
            labels=['Small', 'Medium', 'Large']
        )
        
        size_analysis = df_interventions.groupby('company_size').agg({
            'mrr': ['count', 'mean'],
            'enhanced_churn_risk': 'mean',
            'needs_intervention': 'sum'
        }).round(2)
        
        print(size_analysis)
        
        return df_interventions
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def main():
    """Main function for quick analysis."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Quick Customer Analysis")
    parser.add_argument(
        "--data-file", 
        type=str, 
        default="data/sample_customers.csv",
        help="Path to customer data file"
    )
    parser.add_argument(
        "--customer", 
        type=str,
        help="Analyze specific customer by name"
    )
    parser.add_argument(
        "--segments", 
        action="store_true",
        help="Compare customer segments"
    )
    
    args = parser.parse_args()
    
    if args.customer:
        analyze_specific_customer(args.data_file, args.customer)
    elif args.segments:
        compare_customer_segments(args.data_file)
    else:
        quick_customer_overview(args.data_file)


if __name__ == "__main__":
    main()
