# pages/dashboard.py

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from utils.constants import *

def show_dashboard(df, model_accuracy):
    """Display the analytics dashboard"""
    
    st.markdown('<h2 class="sub-header">📊 Loan Approval Analytics Dashboard</h2>', 
                unsafe_allow_html=True)
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        approval_rate = (df['Approval_Status'].sum() / len(df)) * 100
        st.markdown(f"""
        <div class="metric-card">
            <h3>📈 Approval Rate</h3>
            <h2>{approval_rate:.1f}%</h2>
            <p>Overall approval percentage</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        avg_cibil = df['CIBIL_Score'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <h3>🏦 Avg CIBIL Score</h3>
            <h2>{avg_cibil:.0f}</h2>
            <p>Average credit score</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        avg_loan = df['Loan_Amount_INR'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <h3>💰 Avg Loan Amount</h3>
            <h2>₹{avg_loan:,.0f}</h2>
            <p>Average loan size</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card">
            <h3>🤖 Model Accuracy</h3>
            <h2>{model_accuracy*100:.1f}%</h2>
            <p>Prediction accuracy</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts row 1
    col1, col2 = st.columns(2)
    
    with col1:
        # CIBIL distribution by approval
        fig = px.histogram(df, x='CIBIL_Score', color='Approval_Status',
                          title='CIBIL Score Distribution by Approval Status',
                          labels={'Approval_Status': 'Approved', 'count': 'Applications'},
                          color_discrete_map={0: '#FF6B6B', 1: '#4ECDC4'},
                          nbins=30)
        fig.update_layout(barmode='overlay', height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Approval by employment
        approval_by_emp = df.groupby('Employment_Type')['Approval_Status'].mean().sort_values()
        fig = px.bar(x=approval_by_emp.values, y=approval_by_emp.index,
                    title='Approval Rate by Employment Type',
                    labels={'x': 'Approval Rate', 'y': 'Employment Type'},
                    orientation='h',
                    color=approval_by_emp.values,
                    color_continuous_scale='Viridis',
                    height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Charts row 2
    col1, col2 = st.columns(2)
    
    with col1:
        # Top cities by approval
        city_approval = df.groupby('City')['Approval_Status'].agg(['mean', 'count']).sort_values('mean', ascending=False).head(10)
        fig = px.bar(x=city_approval.index, y=city_approval['mean'],
                    title='Top 10 Cities by Approval Rate',
                    labels={'mean': 'Approval Rate', 'City': 'City'},
                    color=city_approval['mean'],
                    color_continuous_scale='Viridis',
                    height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # DTI impact
        dti_bins = pd.cut(df['DTI_Ratio'], bins=10)
        approval_by_dti = df.groupby(dti_bins)['Approval_Status'].mean()
        fig = px.line(x=approval_by_dti.index.astype(str), y=approval_by_dti.values,
                     title='Impact of DTI Ratio on Approval',
                     labels={'x': 'DTI Ratio Range', 'y': 'Approval Rate'},
                     markers=True, height=400)
        fig.update_traces(line_color='#FF6B6B', marker_color='#4ECDC4', marker_size=8)
        st.plotly_chart(fig, use_container_width=True)
    
    # Additional insights
    st.markdown("---")
    st.markdown('<div class="info-box">', unsafe_allow_html=True)
    st.markdown("### 🔍 Key Insights & Recommendations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Most Important Factors for Approval:**")
        factors = {
            'CIBIL Score': 'Very High (40% weight)',
            'DTI Ratio': 'High (25% weight)',
            'Employment Stability': 'Medium-High (15% weight)',
            'Income Level': 'Medium (10% weight)',
            'Existing Loans': 'Medium (10% weight)'
        }
        for factor, importance in factors.items():
            st.markdown(f"- **{factor}**: {importance}")
    
    with col2:
        rejected = df[df['Approval_Status'] == 0]
        if len(rejected) > 0:
            st.markdown("**Top Rejection Reasons:**")
            reasons = []
            if rejected['CIBIL_Score'].mean() < 650:
                reasons.append(f"🔴 Low CIBIL Score ({rejected['CIBIL_Score'].mean():.0f})")
            if rejected['DTI_Ratio'].mean() > 0.5:
                reasons.append(f"🔴 High DTI Ratio ({rejected['DTI_Ratio'].mean():.2f})")
            if rejected['Existing_Loans'].mean() > 2:
                reasons.append(f"🔴 Multiple existing loans ({rejected['Existing_Loans'].mean():.1f})")
            for reason in reasons:
                st.markdown(reason)
    
    st.markdown('</div>', unsafe_allow_html=True)