# app_fixed.py - Complete working loan approval system

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import warnings
warnings.filterwarnings('ignore')

# Set page config
st.set_page_config(
    page_title="Loan Approval Predictor - India",
    page_icon="💰",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1E88E5;
        text-align: center;
        padding: 1rem;
    }
    .success-box {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 4px solid #28a745;
    }
    .warning-box {
        background-color: #fff3cd;
        color: #856404;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border-left: 4px solid #ffc107;
    }
    .info-box {
        background-color: #cfe2ff;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ==================== DATA GENERATION ====================
@st.cache_data
def generate_indian_loan_data(n_samples=3000):
    """Generate synthetic loan data for Indian market"""
    np.random.seed(42)
    
    # Demographics
    age = np.random.randint(22, 60, n_samples)
    
    # Income (INR) - skewed distribution
    income = np.random.gamma(2, 30000, n_samples) + 30000
    income = np.clip(income, 20000, 800000).astype(int)
    
    # Employment type
    employment = np.random.choice(
        ['Salaried', 'Self-Employed', 'Business', 'Government'], 
        n_samples, 
        p=[0.5, 0.2, 0.15, 0.15]
    )
    
    # Employment years
    exp_years = np.random.exponential(5, n_samples)
    exp_years = np.clip(exp_years, 0, 35).round(1)
    
    # CIBIL score (300-900)
    cibil = np.random.normal(720, 80, n_samples)
    cibil = np.clip(cibil, 300, 900).round(0).astype(int)
    
    # Existing loans
    existing_loans = np.random.poisson(0.5, n_samples)
    existing_loans = np.clip(existing_loans, 0, 4).astype(int)
    
    # Loan details
    loan_amount = np.random.gamma(2, 150000, n_samples) + 50000
    loan_amount = np.clip(loan_amount, 50000, 2500000).astype(int)
    
    loan_tenure = np.random.choice([12, 24, 36, 48, 60, 72, 84, 96, 108, 120], n_samples)
    
    interest_rate = np.random.normal(10.5, 2, n_samples)
    interest_rate = np.clip(interest_rate, 6, 24).round(2)
    
    # Location
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune', 'Ahmedabad']
    city = np.random.choice(cities, n_samples)
    
    # Education
    education = np.random.choice(['Graduate', 'Post-Graduate', 'Professional', 'Under-Graduate'], 
                                 n_samples, p=[0.45, 0.25, 0.15, 0.15])
    
    # Dependents
    dependents = np.random.choice([0, 1, 2, 3], n_samples, p=[0.35, 0.35, 0.2, 0.1])
    
    # Calculate EMI safely
    def calculate_emi_safe(principal, rate, tenure):
        """Safe EMI calculation"""
        if principal <= 0 or tenure <= 0:
            return 0
        monthly_rate = rate / 12 / 100
        if monthly_rate == 0:
            return principal / tenure
        try:
            emi = principal * monthly_rate * (1 + monthly_rate)**tenure / ((1 + monthly_rate)**tenure - 1)
            return emi if np.isfinite(emi) else principal / tenure
        except:
            return principal / tenure
    
    # Calculate EMI for each row
    emi_values = []
    for i in range(n_samples):
        emi = calculate_emi_safe(loan_amount[i], interest_rate[i], loan_tenure[i])
        emi_values.append(emi)
    
    emi = np.array(emi_values)
    monthly_income = income / 12
    dti_ratio = emi / monthly_income
    dti_ratio = np.clip(dti_ratio, 0, 1).round(3)
    
    # Calculate approval logic
    approval_scores = []
    for i in range(n_samples):
        # CIBIL contribution (40%)
        cibil_score_norm = (cibil[i] - 300) / 600
        
        # DTI contribution (25%)
        dti_score = 1 - dti_ratio[i]
        
        # Employment contribution (15%)
        emp_score = 0.15
        if employment[i] == 'Government':
            emp_score = 0.25
        elif employment[i] == 'Salaried':
            emp_score = 0.2
        elif employment[i] == 'Business':
            emp_score = 0.18
        
        emp_score += min(exp_years[i] / 20, 0.15)
        
        # Income contribution (10%)
        income_score = min(income[i] / 300000, 0.1)
        
        # Existing loans penalty (10%)
        loan_penalty = max(0, existing_loans[i] * 0.05)
        
        # Final score
        final_score = (cibil_score_norm * 0.4 + dti_score * 0.25 + 
                      emp_score * 0.15 + income_score * 0.1 - loan_penalty * 0.1)
        
        approval_scores.append(final_score)
    
    approval_scores = np.array(approval_scores)
    approval_status = (approval_scores > 0.55).astype(int)
    
    # Add some realistic exceptions
    for i in range(n_samples):
        # High CIBIL but very high DTI - sometimes rejected
        if cibil[i] > 750 and dti_ratio[i] > 0.65:
            approval_status[i] = np.random.choice([0, 1], p=[0.3, 0.7])
        # Low CIBIL but very low DTI - sometimes approved
        elif cibil[i] < 600 and dti_ratio[i] < 0.25:
            approval_status[i] = np.random.choice([0, 1], p=[0.6, 0.4])
    
    # Create DataFrame
    df = pd.DataFrame({
        'Applicant_ID': [f'IND{str(i).zfill(6)}' for i in range(n_samples)],
        'Age': age,
        'Annual_Income_INR': income,
        'Employment_Type': employment,
        'Employment_Years': exp_years,
        'CIBIL_Score': cibil,
        'Existing_Loans': existing_loans,
        'Loan_Amount_INR': loan_amount,
        'Loan_Tenure_Months': loan_tenure,
        'Interest_Rate': interest_rate,
        'City': city,
        'Education': education,
        'Dependents': dependents,
        'EMI_INR': emi.astype(int),
        'DTI_Ratio': dti_ratio,
        'Approval_Status': approval_status
    })
    
    return df

# ==================== TRAIN MODEL ====================
@st.cache_resource
def train_approval_model(df):
    """Train machine learning model"""
    # Prepare features
    feature_cols = ['Age', 'Annual_Income_INR', 'Employment_Years', 'CIBIL_Score', 
                   'Existing_Loans', 'Loan_Amount_INR', 'Loan_Tenure_Months', 
                   'Interest_Rate', 'Dependents', 'DTI_Ratio']
    
    categorical_cols = ['Employment_Type', 'City', 'Education']
    
    # Encode categorical
    df_encoded = df.copy()
    encoders = {}
    
    for col in categorical_cols:
        le = LabelEncoder()
        df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))
        encoders[col] = le
    
    # Prepare X and y
    X = df_encoded[feature_cols + categorical_cols]
    y = df_encoded['Approval_Status']
    
    # Split and scale
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    model.fit(X_train_scaled, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test_scaled)
    accuracy = accuracy_score(y_test, y_pred)
    
    return model, scaler, encoders, feature_cols, categorical_cols, accuracy

# ==================== PREDICTION FUNCTION ====================
def predict_loan(model, scaler, encoders, feature_cols, categorical_cols, user_input):
    """Make prediction"""
    input_df = pd.DataFrame([user_input])
    
    # Encode categorical
    for col in categorical_cols:
        if col in input_df.columns:
            val = user_input[col]
            if val in encoders[col].classes_:
                input_df[col] = encoders[col].transform([val])[0]
            else:
                input_df[col] = encoders[col].transform([encoders[col].classes_[0]])[0]
    
    # Prepare features
    X_input = input_df[feature_cols + categorical_cols]
    
    # Scale
    X_scaled = scaler.transform(X_input)
    
    # Predict
    prediction = model.predict(X_scaled)[0]
    probability = model.predict_proba(X_scaled)[0]
    
    return prediction, probability

# ==================== TIPS FUNCTION ====================
def get_improvement_tips(cibil, dti, existing_loans, exp_years):
    """Generate personalized tips"""
    tips = []
    
    if cibil < 650:
        tips.append("🔴 **Improve CIBIL Score**: Pay all bills on time, keep credit utilization below 30%")
    elif cibil < 720:
        tips.append("🟡 **Maintain Good CIBIL**: Avoid multiple credit inquiries in short period")
    
    if dti > 0.5:
        tips.append("🔴 **Reduce DTI Ratio**: Pay off small loans, increase income or reduce EMI burden")
    
    if existing_loans > 2:
        tips.append("🔴 **Consolidate Loans**: Close or consolidate existing loans before new application")
    
    if exp_years < 2:
        tips.append("🟡 **Build Work History**: Consider applying after 2+ years of stable employment")
    
    if len(tips) == 0:
        tips.append("✅ **Great Profile!** Your financial parameters look good for loan approval")
    
    tips.append("📋 **Documentation**: Ensure all documents (ITR, bank statements, ID proof) are ready")
    
    return tips

# ==================== MAIN APP ====================
def main():
    st.markdown('<h1 class="main-header">🏦 Loan Approval Prediction System - India</h1>', 
                unsafe_allow_html=True)
    
    # Generate data
    with st.spinner("Generating Indian loan data..."):
        df = generate_indian_loan_data(3000)
    
    # Train model
    with st.spinner("Training prediction model..."):
        model, scaler, encoders, feature_cols, categorical_cols, accuracy = train_approval_model(df)
    
    # Sidebar
    st.sidebar.success(f"✅ Model Ready | Accuracy: {accuracy*100:.1f}%")
    st.sidebar.markdown("---")
    
    # Navigation
    page = st.sidebar.radio(
        "Navigate",
        ["📊 Dashboard", "🔮 Predict Loan", "💡 Approval Tips", "📊 Data Explorer"]
    )
    
    if page == "📊 Dashboard":
        # Dashboard
        st.subheader("📊 Loan Analytics Dashboard")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            approval_rate = (df['Approval_Status'].sum() / len(df)) * 100
            st.metric("Approval Rate", f"{approval_rate:.1f}%")
        with col2:
            st.metric("Avg CIBIL Score", f"{df['CIBIL_Score'].mean():.0f}")
        with col3:
            st.metric("Avg Loan Amount", f"₹{df['Loan_Amount_INR'].mean():,.0f}")
        with col4:
            st.metric("Model Accuracy", f"{accuracy*100:.1f}%")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            fig = plt.histogram(df, x='CIBIL_Score', color='Approval_Status', 
                               title='CIBIL Score Distribution',
                               color_discrete_map={0: '#FF6B6B', 1: '#4ECDC4'},
                               nbins=30)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            approval_by_emp = df.groupby('Employment_Type')['Approval_Status'].mean()
            fig = plt.bar(x=approval_by_emp.values, y=approval_by_emp.index, 
                         title='Approval by Employment', orientation='h')
            st.plotly_chart(fig, use_container_width=True)
        
        # City analysis
        city_approval = df.groupby('City')['Approval_Status'].mean().sort_values(ascending=False).head(8)
        fig = plt.bar(x=city_approval.index, y=city_approval.values, 
                     title='Approval Rate by City')
        st.plotly_chart(fig, use_container_width=True)
    
    elif page == "🔮 Predict Loan":
        st.subheader("🔮 Check Your Loan Approval Chances")
        
        col1, col2 = st.columns(2)
        
        with col1:
            age = st.slider("Age", 22, 60, 30)
            income = st.number_input("Annual Income (₹)", 50000, 10000000, 600000, 50000)
            employment = st.selectbox("Employment Type", ['Salaried', 'Self-Employed', 'Business', 'Government'])
            exp_years = st.slider("Years of Experience", 0.0, 35.0, 5.0, 0.5)
            cibil = st.slider("CIBIL Score", 300, 900, 720)
        
        with col2:
            existing_loans = st.number_input("Existing Loans", 0, 5, 0)
            loan_amount = st.number_input("Loan Amount (₹)", 50000, 2500000, 500000, 50000)
            tenure = st.selectbox("Loan Tenure (Months)", [12, 24, 36, 48, 60, 72, 84, 96, 108, 120])
            interest = st.slider("Interest Rate (%)", 6.0, 18.0, 10.5, 0.5)
            city = st.selectbox("City", ['Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Kolkata', 'Pune', 'Ahmedabad'])
            dependents = st.selectbox("Dependents", [0, 1, 2, 3])
        
        if st.button("🔍 Check Approval", use_container_width=True):
            # Calculate DTI
            monthly_income = income / 12
            
            # Calculate EMI safely
            monthly_rate = interest / 12 / 100
            if monthly_rate == 0:
                emi = loan_amount / tenure
            else:
                emi = loan_amount * monthly_rate * (1 + monthly_rate)**tenure / ((1 + monthly_rate)**tenure - 1)
            
            dti = emi / monthly_income if monthly_income > 0 else 1
            dti = min(dti, 1.0)
            
            # Prepare input
            user_data = {
                'Age': age,
                'Annual_Income_INR': income,
                'Employment_Type': employment,
                'Employment_Years': exp_years,
                'CIBIL_Score': cibil,
                'Existing_Loans': existing_loans,
                'Loan_Amount_INR': loan_amount,
                'Loan_Tenure_Months': tenure,
                'Interest_Rate': interest,
                'City': city,
                'Education': 'Graduate',
                'Dependents': dependents,
                'DTI_Ratio': dti
            }
            
            # Predict
            prediction, probability = predict_loan(model, scaler, encoders, 
                                                  feature_cols, categorical_cols, user_data)
            
            # Show result
            if prediction == 1:
                st.markdown(f"""
                <div class="success-box">
                    <h3>✅ Loan Likely to be APPROVED!</h3>
                    <p>Approval Probability: <strong>{probability[1]*100:.1f}%</strong></p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="warning-box">
                    <h3>⚠️ Loan Likely to be REJECTED</h3>
                    <p>Approval Probability: <strong>{probability[1]*100:.1f}%</strong></p>
                </div>
                """, unsafe_allow_html=True)
            
            # Show tips
            st.subheader("💡 Tips to Improve Your Chances")
            tips = get_improvement_tips(cibil, dti, existing_loans, exp_years)
            for tip in tips:
                st.markdown(tip)
    
    elif page == "💡 Approval Tips":
        st.subheader("💡 Expert Tips for Loan Approval")
        
        with st.expander("📊 Credit Score Improvement", expanded=True):
            st.markdown("""
            - **Pay on Time**: Always pay credit card bills and EMIs by due date
            - **Credit Utilization**: Keep credit card usage below 30% of limit
            - **Avoid Multiple Inquiries**: Don't apply for multiple loans simultaneously
            - **Check Credit Report**: Review CIBIL report annually for errors
            """)
        
        with st.expander("💰 Income & Employment"):
            st.markdown("""
            - **Stable Job**: 2+ years in current job improves chances
            - **Show All Income**: Include rental, investment, freelance income
            - **ITR Filing**: Maintain 3 years of Income Tax Returns
            - **Bank Statements**: Show regular income credits
            """)
        
        with st.expander("💳 Debt Management"):
            st.markdown("""
            - **Keep DTI Low**: Ensure EMI is less than 40% of monthly income
            - **Close Small Loans**: Pay off smaller loans before applying
            - **Avoid New Debt**: Don't take new loans 6 months before application
            """)
        
        with st.expander("📋 Documentation"):
            st.markdown("""
            **Essential Documents:**
            - PAN Card and Aadhaar Card
            - Last 3 years ITR filings
            - Last 6 months bank statements
            - Salary slips (last 3 months)
            - Employment certificate
            - Property documents (for secured loans)
            """)
        
        with st.expander("🏦 Government Schemes"):
            st.markdown("""
            - **PMAY**: Subsidized home loans for EWS/LIG categories
            - **MUDRA**: Loans up to ₹10 lakhs for small businesses
            - **Stand-Up India**: For SC/ST and women entrepreneurs
            """)
    
    else:  # Data Explorer
        st.subheader("📊 Explore Loan Data")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.selectbox("Approval Status", ["All", "Approved", "Rejected"])
        with col2:
            city_filter = st.selectbox("City", ["All"] + sorted(df['City'].unique().tolist()))
        with col3:
            min_cibil = st.slider("Min CIBIL Score", 300, 900, 300)
        
        # Apply filters
        filtered_df = df.copy()
        if status_filter != "All":
            filtered_df = filtered_df[filtered_df['Approval_Status'] == (1 if status_filter == "Approved" else 0)]
        if city_filter != "All":
            filtered_df = filtered_df[filtered_df['City'] == city_filter]
        filtered_df = filtered_df[filtered_df['CIBIL_Score'] >= min_cibil]
        
        st.info(f"Showing {len(filtered_df)} records")
        
        # Display data
        st.dataframe(filtered_df.head(100), use_container_width=True)
        
        # Download
        csv = filtered_df.to_csv(index=False)
        st.download_button("📥 Download Data", csv, "loan_data.csv", "text/csv")

if __name__ == "__main__":
    main()