# pages/data_explorer.py

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

def show_data_explorer(df):
    """Display interactive data explorer"""
    
    st.markdown('<h2 class="sub-header">📊 Interactive Data Explorer</h2>', 
                unsafe_allow_html=True)
    
    # Sidebar filters
    st.sidebar.markdown("### 🔍 Filter Data")
    
    # Approval filter
    approval_filter = st.sidebar.selectbox(
        "Approval Status", 
        ["All", "Approved", "Rejected"]
    )
    
    # City filter
    cities = ['All'] + sorted(df['City'].unique().tolist())
    city_filter = st.sidebar.selectbox("City", cities)
    
    # CIBIL score range
    min_cibil = st.sidebar.slider(
        "Min CIBIL Score", 
        int(df['CIBIL_Score'].min()), 
        int(df['CIBIL_Score'].max()), 
        int(df['CIBIL_Score'].min())
    )
    
    # Income range
    min_income = st.sidebar.number_input(
        "Min Annual Income (₹)", 
        min_value=int(df['Annual_Income_INR'].min()),
        max_value=int(df['Annual_Income_INR'].max()),
        value=int(df['Annual_Income_INR'].min())
    )
    
    # Employment type filter
    emp_types = ['All'] + sorted(df['Employment_Type'].unique().tolist())
    emp_filter = st.sidebar.selectbox("Employment Type", emp_types)
    
    # Apply filters
    filtered_df = df.copy()
    
    if approval_filter != "All":
        filtered_df = filtered_df[filtered_df['Approval_Status'] == (1 if approval_filter == "Approved" else 0)]
    
    if city_filter != "All":
        filtered_df = filtered_df[filtered_df['City'] == city_filter]
    
    filtered_df = filtered_df[filtered_df['CIBIL_Score'] >= min_cibil]
    filtered_df = filtered_df[filtered_df['Annual_Income_INR'] >= min_income]
    
    if emp_filter != "All":
        filtered_df = filtered_df[filtered_df['Employment_Type'] == emp_filter]
    
    # Display stats
    st.markdown(f"""
    <div class="info-box">
        <h3>📈 Dataset Statistics</h3>
        <p>Showing <strong>{len(filtered_df)}</strong> records out of <strong>{len(df)}</strong> total records</p>
        <p>Approval Rate: <strong>{(filtered_df['Approval_Status'].sum() / len(filtered_df) * 100 if len(filtered_df) > 0 else 0):.1f}%</strong></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Data table
    st.markdown("### 📋 Data Preview")
    st.dataframe(filtered_df.head(100), use_container_width=True)
    
    # Summary statistics
    with st.expander("📊 Summary Statistics"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Numerical Features**")
            numeric_cols = filtered_df.select_dtypes(include=['float64', 'int64']).columns
            st.dataframe(filtered_df[numeric_cols].describe(), use_container_width=True)
        
        with col2:
            st.markdown("**Categorical Features**")
            categorical_cols = filtered_df.select_dtypes(include=['object']).columns
            for col in categorical_cols[:3]:  # Limit to first 3 for brevity
                st.markdown(f"**{col}**")
                st.dataframe(filtered_df[col].value_counts().head(10), use_container_width=True)
    
    # Download button
    st.markdown("### 💾 Download Data")
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="📥 Download filtered data as CSV",
        data=csv,
        file_name=f"loan_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv",
        use_container_width=True
    )
    
    # Quick visualizations
    st.markdown("### 📊 Quick Visualizations")
    
    viz_type = st.selectbox(
        "Select Visualization",
        ["Approval by CIBIL Score", "Income Distribution", "DTI vs Approval", "City-wise Approval"]
    )
    
    if viz_type == "Approval by CIBIL Score":
        fig = px.histogram(filtered_df, x='CIBIL_Score', color='Approval_Status',
                          title='CIBIL Score Distribution',
                          color_discrete_map={0: '#FF6B6B', 1: '#4ECDC4'},
                          nbins=30)
        st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "Income Distribution":
        fig = px.box(filtered_df, x='Approval_Status', y='Annual_Income_INR',
                    title='Income Distribution by Approval Status',
                    labels={'Approval_Status': 'Approved', 'Annual_Income_INR': 'Annual Income (₹)'},
                    color='Approval_Status',
                    color_discrete_map={0: '#FF6B6B', 1: '#4ECDC4'})
        st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "DTI vs Approval":
        fig = px.scatter(filtered_df, x='DTI_Ratio', y='CIBIL_Score',
                        color='Approval_Status', size='Loan_Amount_INR',
                        title='DTI Ratio vs CIBIL Score',
                        labels={'DTI_Ratio': 'Debt-to-Income Ratio', 'CIBIL_Score': 'CIBIL Score'},
                        color_discrete_map={0: '#FF6B6B', 1: '#4ECDC4'},
                        hover_data=['Annual_Income_INR', 'Loan_Amount_INR'])
        st.plotly_chart(fig, use_container_width=True)
    
    else:
        city_approval = filtered_df.groupby('City')['Approval_Status'].agg(['mean', 'count']).sort_values('mean', ascending=False).head(15)
        fig = px.bar(x=city_approval.index, y=city_approval['mean'],
                    title='Approval Rate by City',
                    labels={'mean': 'Approval Rate', 'x': 'City'},
                    color=city_approval['mean'],
                    color_continuous_scale='Viridis')
        st.plotly_chart(fig, use_container_width=True)