#!/usr/bin/env python3
"""
Main Streamlit application for Customer Intervention Agent.
Provides a web interface for customer analysis and intervention management.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

# Add logic directory to path
sys.path.append(str(Path(__file__).parent / "logic"))

from logic.data_loader import load_csv_data, validate_customer_data, get_data_summary
from logic.data_cleaning import clean_customer_data
from logic.analysis import (
    calculate_churn_risk_score,
    identify_intervention_candidates,
    recommend_interventions,
    generate_customer_segments,
    calculate_retention_metrics
)

# Page configuration
st.set_page_config(
    page_title="Customer Intervention Agent",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .intervention-high { color: #d62728; font-weight: bold; }
    .intervention-medium { color: #ff7f0e; font-weight: bold; }
    .intervention-low { color: #2ca02c; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">🚨 Customer Intervention Agent</h1>', unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("📊 Data Input")
    
    # File upload
    uploaded_file = st.sidebar.file_uploader(
        "Upload Customer Data (CSV)",
        type=['csv'],
        help="Upload your customer data CSV file"
    )
    
    # Use sample data if no file uploaded
    if uploaded_file is None:
        st.sidebar.info("📁 Using sample data (data/sample_customers.csv)")
        data_file = "data/sample_customers.csv"
    else:
        data_file = uploaded_file
        st.sidebar.success("✅ File uploaded successfully!")
    
    # Load and process data
    try:
        if uploaded_file is None:
            df = load_csv_data(data_file)
        else:
            df = pd.read_csv(uploaded_file)
        
        # Validate data
        validation_results = validate_customer_data(df)
        if not validation_results['is_valid']:
            st.error(f"❌ Data validation failed: {validation_results['errors']}")
            st.warning(f"⚠️ Warnings: {validation_results['warnings']}")
            return
        
        # Process data
        with st.spinner("🔄 Processing customer data..."):
            df_clean = clean_customer_data(df)
            df_analyzed = calculate_churn_risk_score(df_clean)
            df_interventions = identify_intervention_candidates(df_analyzed)
            df_recommendations = recommend_interventions(df_interventions)
            df_segmented = generate_customer_segments(df_recommendations)
        
        st.success(f"✅ Data processed successfully! {len(df_segmented)} customers analyzed.")
        
        # Display metrics
        display_metrics(df_segmented)
        
        # Display charts
        display_charts(df_segmented)
        
        # Display customer table
        display_customer_table(df_segmented)
        
        # Intervention management
        display_intervention_management(df_segmented)
        
    except Exception as e:
        st.error(f"❌ Error processing data: {e}")
        st.exception(e)


def display_metrics(df):
    """Display key metrics in cards."""
    st.header("📊 Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3>Total Customers</h3>
            <h2>{}</h2>
        </div>
        """.format(len(df)), unsafe_allow_html=True)
    
    with col2:
        active_customers = df.get('is_active', pd.Series()).sum() if 'is_active' in df.columns else 0
        st.markdown("""
        <div class="metric-card">
            <h3>Active Customers</h3>
            <h2>{}</h2>
        </div>
        """.format(active_customers), unsafe_allow_html=True)
    
    with col3:
        total_mrr = df.get('mrr', pd.Series()).sum() if 'mrr' in df.columns else 0
        st.markdown("""
        <div class="metric-card">
            <h3>Total MRR</h3>
            <h2>${:,.0f}</h2>
        </div>
        """.format(total_mrr), unsafe_allow_html=True)
    
    with col4:
        intervention_count = df['needs_intervention'].sum() if 'needs_intervention' in df.columns else 0
        st.markdown("""
        <div class="metric-card">
            <h3>Need Intervention</h3>
            <h2>{}</h2>
        </div>
        """.format(intervention_count), unsafe_allow_html=True)


def display_charts(df):
    """Display interactive charts."""
    st.header("📈 Customer Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Churn risk distribution
        if 'enhanced_churn_risk' in df.columns:
            fig = px.histogram(
                df, 
                x='enhanced_churn_risk',
                nbins=20,
                title="Churn Risk Distribution",
                labels={'enhanced_churn_risk': 'Churn Risk', 'count': 'Number of Customers'}
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        # Plan distribution
        if 'plan' in df.columns:
            plan_counts = df['plan'].value_counts()
            fig = px.pie(
                values=plan_counts.values,
                names=plan_counts.index,
                title="Customer Plan Distribution"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Health score vs Churn risk
        if 'health_score' in df.columns and 'enhanced_churn_risk' in df.columns:
            fig = px.scatter(
                df,
                x='health_score',
                y='enhanced_churn_risk',
                color='needs_intervention' if 'needs_intervention' in df.columns else None,
                title="Health Score vs Churn Risk",
                labels={'health_score': 'Health Score', 'enhanced_churn_risk': 'Churn Risk'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Customer segments
        if 'customer_segment' in df.columns:
            segment_counts = df['customer_segment'].value_counts()
            fig = px.bar(
                x=segment_counts.index,
                y=segment_counts.values,
                title="Customer Segments",
                labels={'x': 'Segment', 'y': 'Count'}
            )
            st.plotly_chart(fig, use_container_width=True)


def display_customer_table(df):
    """Display customer data table with filters."""
    st.header("👥 Customer Data")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        plan_filter = st.selectbox(
            "Filter by Plan",
            ["All"] + list(df['plan'].unique()) if 'plan' in df.columns else ["All"]
        )
    
    with col2:
        intervention_filter = st.selectbox(
            "Filter by Intervention Need",
            ["All", "Yes", "No"]
        )
    
    with col3:
        urgency_filter = st.selectbox(
            "Filter by Urgency",
            ["All", "High", "Medium", "Low"]
        )
    
    # Apply filters
    filtered_df = df.copy()
    
    if plan_filter != "All" and 'plan' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['plan'] == plan_filter]
    
    if intervention_filter != "All" and 'needs_intervention' in filtered_df.columns:
        if intervention_filter == "Yes":
            filtered_df = filtered_df[filtered_df['needs_intervention'] == True]
        else:
            filtered_df = filtered_df[filtered_df['needs_intervention'] == False]
    
    if urgency_filter != "All" and 'intervention_urgency' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['intervention_urgency'] == urgency_filter]
    
    # Display table
    st.dataframe(
        filtered_df,
        use_container_width=True,
        height=400
    )


def display_intervention_management(df):
    """Display intervention management interface."""
    st.header("🚨 Intervention Management")
    
    # Get customers needing intervention
    intervention_customers = df[df['needs_intervention'] == True] if 'needs_intervention' in df.columns else df
    
    if len(intervention_customers) == 0:
        st.info("🎉 No customers currently need intervention!")
        return
    
    # Group by urgency
    if 'intervention_urgency' in intervention_customers.columns:
        high_priority = intervention_customers[intervention_customers['intervention_urgency'] == 'High']
        medium_priority = intervention_customers[intervention_customers['intervention_urgency'] == 'Medium']
        low_priority = intervention_customers[intervention_customers['intervention_urgency'] == 'Low']
        
        # High priority customers
        if len(high_priority) > 0:
            st.subheader("🚨 High Priority Interventions")
            for _, customer in high_priority.iterrows():
                with st.expander(f"🚨 {customer['name']} - {customer.get('recommended_intervention', 'Intervention needed')}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Company:** {customer['company']}")
                        st.write(f"**Plan:** {customer['plan']}")
                        st.write(f"**MRR:** ${customer['mrr']:,.2f}")
                        st.write(f"**Churn Risk:** {customer.get('enhanced_churn_risk', 0):.1%}")
                    with col2:
                        st.write(f"**Health Score:** {customer['health_score']}")
                        st.write(f"**Last Login:** {customer.get('last_login', 'N/A')}")
                        st.write(f"**Support Tickets:** {customer['support_tickets']}")
                        if st.button(f"Send {customer.get('recommended_intervention', 'Intervention')}", key=f"high_{customer['id']}"):
                            st.success(f"✅ {customer.get('recommended_intervention', 'Intervention')} sent to {customer['name']}")
        
        # Medium priority customers
        if len(medium_priority) > 0:
            st.subheader("⚠️ Medium Priority Interventions")
            for _, customer in medium_priority.iterrows():
                with st.expander(f"⚠️ {customer['name']} - {customer.get('recommended_intervention', 'Intervention needed')}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Company:** {customer['company']}")
                        st.write(f"**Plan:** {customer['plan']}")
                        st.write(f"**MRR:** ${customer['mrr']:,.2f}")
                        st.write(f"**Churn Risk:** {customer.get('enhanced_churn_risk', 0):.1%}")
                    with col2:
                        st.write(f"**Health Score:** {customer['health_score']}")
                        st.write(f"**Last Login:** {customer.get('last_login', 'N/A')}")
                        st.write(f"**Support Tickets:** {customer['support_tickets']}")
                        if st.button(f"Send {customer.get('recommended_intervention', 'Intervention')}", key=f"medium_{customer['id']}"):
                            st.success(f"✅ {customer.get('recommended_intervention', 'Intervention')} sent to {customer['name']}")
        
        # Low priority customers
        if len(low_priority) > 0:
            st.subheader("📧 Low Priority Interventions")
            for _, customer in low_priority.iterrows():
                with st.expander(f"📧 {customer['name']} - {customer.get('recommended_intervention', 'Intervention needed')}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Company:** {customer['company']}")
                        st.write(f"**Plan:** {customer['plan']}")
                        st.write(f"**MRR:** ${customer['mrr']:,.2f}")
                        st.write(f"**Churn Risk:** {customer.get('enhanced_churn_risk', 0):.1%}")
                    with col2:
                        st.write(f"**Health Score:** {customer['health_score']}")
                        st.write(f"**Last Login:** {customer.get('last_login', 'N/A')}")
                        st.write(f"**Support Tickets:** {customer['support_tickets']}")
                        if st.button(f"Send {customer.get('recommended_intervention', 'Intervention')}", key=f"low_{customer['id']}"):
                            st.success(f"✅ {customer.get('recommended_intervention', 'Intervention')} sent to {customer['name']}")


if __name__ == "__main__":
    main()
