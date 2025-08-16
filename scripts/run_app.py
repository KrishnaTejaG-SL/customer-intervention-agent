#!/usr/bin/env python3
"""
Main application script for customer intervention agent.
Orchestrates the complete workflow from data loading to intervention execution.
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
from logic.data_loader import load_csv_data, validate_customer_data, get_data_summary
from logic.data_cleaning import clean_customer_data
from logic.analysis import (
    calculate_churn_risk_score,
    identify_intervention_candidates,
    recommend_interventions,
    calculate_customer_lifetime_value,
    generate_customer_segments,
    calculate_retention_metrics
)
from logic.notifications import NotificationManager
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_customer_intervention_workflow(data_file_path: str = None) -> dict:
    """
    Run the complete customer intervention workflow.
    
    Args:
        data_file_path: Path to customer data file (CSV or JSON)
        
    Returns:
        Dictionary with workflow results
    """
    logger.info("Starting customer intervention workflow...")
    
    try:
        # Step 1: Load and validate data
        logger.info("Step 1: Loading and validating customer data...")
        
        if data_file_path is None:
            # Use default sample data
            data_file_path = "data/sample_customers.csv"
        
        if data_file_path.endswith('.csv'):
            df = load_csv_data(data_file_path)
        else:
            from logic.data_loader import load_json_data
            data = load_json_data(data_file_path)
            df = pd.DataFrame(data)
        
        # Validate data
        validation_results = validate_customer_data(df)
        if not validation_results['is_valid']:
            logger.error(f"Data validation failed: {validation_results['errors']}")
            return {"error": "Data validation failed", "details": validation_results}
        
        logger.info(f"Data loaded successfully: {len(df)} customers")
        
        # Step 2: Clean and preprocess data
        logger.info("Step 2: Cleaning and preprocessing data...")
        df_clean = clean_customer_data(df)
        logger.info("Data cleaning completed")
        
        # Step 3: Analyze customer data
        logger.info("Step 3: Analyzing customer data...")
        
        # Calculate enhanced churn risk
        df_analyzed = calculate_churn_risk_score(df_clean)
        
        # Identify intervention candidates
        df_interventions = identify_intervention_candidates(df_analyzed)
        
        # Recommend specific interventions
        df_recommendations = recommend_interventions(df_interventions)
        
        # Calculate customer lifetime value
        df_clv = calculate_customer_lifetime_value(df_recommendations)
        
        # Generate customer segments
        df_segmented = generate_customer_segments(df_clv)
        
        logger.info("Customer analysis completed")
        
        # Step 4: Generate insights and metrics
        logger.info("Step 4: Generating insights and metrics...")
        
        # Get data summary
        summary = get_data_summary(df_segmented)
        
        # Calculate retention metrics
        retention_metrics = calculate_retention_metrics(df_segmented)
        
        # Count intervention needs
        intervention_summary = {
            'total_customers': len(df_segmented),
            'customers_needing_intervention': df_segmented['needs_intervention'].sum(),
            'intervention_breakdown': df_segmented['recommended_intervention'].value_counts().to_dict(),
            'urgency_breakdown': df_segmented['intervention_urgency'].value_counts().to_dict(),
            'segment_breakdown': df_segmented['customer_segment'].value_counts().to_dict()
        }
        
        logger.info("Insights generation completed")
        
        # Step 5: Save processed data and results
        logger.info("Step 5: Saving processed data and results...")
        
        # Create outputs directory if it doesn't exist
        outputs_dir = Path("outputs")
        outputs_dir.mkdir(exist_ok=True)
        
        # Save processed data
        processed_data_path = outputs_dir / "processed_customers.csv"
        df_segmented.to_csv(processed_data_path, index=False)
        logger.info(f"Processed data saved to {processed_data_path}")
        
        # Save summary tables
        summary_table = pd.DataFrame([summary])
        summary_table_path = outputs_dir / "tables" / "customer_summary.csv"
        summary_table_path.parent.mkdir(exist_ok=True)
        summary_table.to_csv(summary_table_path, index=False)
        
        # Save intervention summary
        intervention_df = df_segmented[df_segmented['needs_intervention'] == True]
        if not intervention_df.empty:
            intervention_path = outputs_dir / "tables" / "intervention_candidates.csv"
            intervention_df.to_csv(intervention_path, index=False)
            logger.info(f"Intervention candidates saved to {intervention_path}")
        
        # Step 6: Prepare for notifications (optional)
        logger.info("Step 6: Preparing notification system...")
        
        # Initialize notification manager
        notification_manager = NotificationManager()
        
        # Get high-priority interventions for immediate action
        high_priority = df_segmented[
            (df_segmented['needs_intervention'] == True) & 
            (df_segmented['intervention_urgency'] == 'High')
        ]
        
        logger.info(f"Found {len(high_priority)} high-priority interventions")
        
        # Step 7: Compile results
        logger.info("Step 7: Compiling workflow results...")
        
        results = {
            "status": "success",
            "workflow_steps_completed": 7,
            "data_summary": summary,
            "retention_metrics": retention_metrics,
            "intervention_summary": intervention_summary,
            "high_priority_customers": len(high_priority),
            "output_files": {
                "processed_data": str(processed_data_path),
                "customer_summary": str(summary_table_path),
                "intervention_candidates": str(intervention_path) if not intervention_df.empty else None
            },
            "next_steps": [
                "Review high-priority intervention candidates",
                "Execute intervention notifications",
                "Monitor customer responses",
                "Update intervention strategies based on results"
            ]
        }
        
        logger.info("Customer intervention workflow completed successfully!")
        return results
        
    except Exception as e:
        logger.error(f"Workflow failed: {e}")
        return {
            "status": "error",
            "error": str(e),
            "workflow_steps_completed": 0
        }


def main():
    """Main function to run the workflow."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Customer Intervention Agent")
    parser.add_argument(
        "--data-file", 
        type=str, 
        help="Path to customer data file (CSV or JSON)"
    )
    parser.add_argument(
        "--execute-notifications", 
        action="store_true",
        help="Execute intervention notifications (requires .env configuration)"
    )
    
    args = parser.parse_args()
    
    # Run the workflow
    results = run_customer_intervention_workflow(args.data_file)
    
    if results["status"] == "success":
        print("\n" + "="*50)
        print("🎉 CUSTOMER INTERVENTION WORKFLOW COMPLETED!")
        print("="*50)
        
        print(f"\n📊 Data Summary:")
        print(f"   Total Customers: {results['data_summary']['total_customers']}")
        print(f"   Active Customers: {results['data_summary']['active_customers']}")
        print(f"   Total MRR: ${results['data_summary']['total_mrr']:,.2f}")
        
        print(f"\n🚨 Intervention Summary:")
        print(f"   Customers Needing Intervention: {results['intervention_summary']['customers_needing_intervention']}")
        print(f"   High Priority: {results['high_priority_customers']}")
        
        print(f"\n📁 Output Files:")
        for file_type, file_path in results['output_files'].items():
            if file_path:
                print(f"   {file_type}: {file_path}")
        
        print(f"\n📋 Next Steps:")
        for i, step in enumerate(results['next_steps'], 1):
            print(f"   {i}. {step}")
        
        # Execute notifications if requested
        if args.execute_notifications:
            print(f"\n📧 Executing intervention notifications...")
            # This would integrate with the notification system
            print("   (Notification execution would happen here)")
            
    else:
        print(f"\n❌ Workflow failed: {results['error']}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
