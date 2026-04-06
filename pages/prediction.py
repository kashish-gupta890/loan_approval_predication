# pages/prediction.py

import streamlit as st
import pandas as pd
import numpy as np
from utils.helpers import calculate_emi, get_approval_tips
from models.predictor import LoanPredictor

def show_prediction(model, scaler, encoders):
    """Display loan prediction interface"""
    
    st.markdown('<h2 class="sub-header">🔮 Check Your Loan Approval Chances</h2>', 
                unsafe_allow_html=True)
    
    st.markdown('<div class="info-box">📝 Enter your details below to get a personalized loan approval prediction</div>', 
                unsafe_allow_html=True)
    
    # Create predictor
    predictor = LoanPredictor(model, scaler, encoders)
    
    # Input form
    with st.form("prediction_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            age = st.slider("Age", 18, 65, 30, help="Your current age")
            annual_income = st.number_input("Annual Income (₹)", 
                                           min_value=50000, 
                                           max_value=10000000, 
                                           value=500000, 
                                           step=50000,
                                           help="Total annual income from all sources")
            employment_type = st.selectbox("Employment Type", 
                                          ['Salaried', 'Self-Employed', 'Business', 'Government', 'Freelancer'])
            employment_years = st.slider("Years of Employment", 0.0, 40.0, 5.0, 0.5)
            cibil_score = st.slider("CIBIL Score", 300, 900, 720,
                                   help="Credit score ranging from 300 to 900")
        
        with col2:
            existing_loans = st.number_input("Number of Existing Loans", 
                                            min_value=0, 
                                            max_value=10, 
                                            value=0, 
                                            step=1)
            loan_amount = st.number_input("Loan Amount Requested (₹)", 
                                         min_value=50000, 
                                         max_value=5000000, 
                                         value=500000, 
                                         step=50000)
            loan_tenure = st.selectbox("Loan Tenure (Months)", 
                                      [12, 24, 36, 48, 60, 72, 84, 96, 108, 120], 
                                      index=4)
            interest_rate = st.slider("Expected Interest Rate (%)", 6.0, 24.0, 10.5, 0.5)
            city = st.selectbox("City", 
                               ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 
                                'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow'])
            dependents = st.selectbox("Number of Dependents", [0, 1, 2, 3, 4])
        
        # Submit button
        submitted = st.form_submit_button("🔍 Check Approval Status", use_container_width=True)
    
    if submitted:
        # Calculate derived metrics
        monthly_income = annual_income / 12
        emi = calculate_emi(loan_amount, interest_rate, loan_tenure)
        dti_ratio = emi / monthly_income if monthly_income > 0 else 1
        dti_ratio = min(dti_ratio, 1.0)  # Cap at 1
        
        # Prepare input
        user_input = {
            'Age': age,
            'Annual_Income_INR': annual_income,
            'Employment_Type': employment_type,
            'Employment_Years': employment_years,
            'CIBIL_Score': cibil_score,
            'Existing_Loans': existing_loans,
            'Loan_Amount_INR': loan_amount,
            'Loan_Tenure_Months': loan_tenure,
            'Interest_Rate': interest_rate,
            'City': city,
            'Property_Type': 'Residential',
            'Education': 'Graduate',
            'Marital_Status': 'Married',
            'Dependents': dependents,
            'DTI_Ratio': dti_ratio
        }
        
        # Make prediction
        with st.spinner('Analyzing your application...'):
            prediction, probability = predictor.predict(user_input)
        
        # Display result
        st.markdown("---")
        
        if prediction == 1:
            st.markdown(f"""
            <div class="success-box">
                <h3>✅ Congratulations! Your loan is likely to be APPROVED!</h3>
                <p>Approval Probability: <strong>{probability[1]*100:.1f}%</strong></p>
                <p>Based on your profile, you have a good chance of getting loan approval.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="warning-box">
                <h3>⚠️ Your loan application is likely to be REJECTED</h3>
                <p>Approval Probability: <strong>{probability[1]*100:.1f}%</strong></p>
                <p>Don't worry! Check the recommendations below to improve your chances.</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Show financial summary
        with st.expander("📊 Financial Summary", expanded=True):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Monthly Income", f"₹{monthly_income:,.0f}")
                st.metric("Monthly EMI", f"₹{emi:,.0f}")
            with col2:
                st.metric("DTI Ratio", f"{dti_ratio:.2%}")
                st.metric("CIBIL Score", f"{cibil_score}")
            with col3:
                st.metric("Loan Amount", f"₹{loan_amount:,.0f}")
                st.metric("Loan Tenure", f"{loan_tenure} months")
        
        # Show personalized tips
        st.markdown("### 💡 Personalized Recommendations to Improve Your Chances")
        tips = get_approval_tips(cibil_score, dti_ratio, existing_loans, employment_years)
        
        for tip in tips:
            with st.expander(f"{'🔴' if tip['priority'] == 'High' else '🟡' if tip['priority'] == 'Medium' else '🟢'} {tip['area']} - Priority: {tip['priority']} | Impact: {tip['impact']}"):
                st.write(f"**Tip:** {tip['tip']}")
                if 'action_items' in tip:
                    st.write("**Action Items:**")
                    for action in tip['action_items']:
                        st.write(f"  • {action}")