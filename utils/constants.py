# utils/constants.py

# Indian Cities
INDIAN_CITIES = [
    'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 
    'Kolkata', 'Pune', 'Ahmedabad', 'Jaipur', 'Lucknow', 
    'Nagpur', 'Indore', 'Bhopal', 'Surat', 'Kanpur'
]

# Employment Types
EMPLOYMENT_TYPES = ['Salaried', 'Self-Employed', 'Business', 'Government', 'Freelancer']
EMPLOYMENT_PROBS = [0.45, 0.20, 0.15, 0.10, 0.10]

# Property Types
PROPERTY_TYPES = ['Residential', 'Commercial', 'Industrial', 'Agricultural']
PROPERTY_PROBS = [0.7, 0.15, 0.1, 0.05]

# Education Levels
EDUCATION_LEVELS = ['Graduate', 'Post-Graduate', 'Professional', 'Under-Graduate', 'Diploma']
EDUCATION_PROBS = [0.4, 0.25, 0.15, 0.15, 0.05]

# Marital Status
MARITAL_STATUS = ['Married', 'Unmarried', 'Divorced', 'Widowed']
MARITAL_PROBS = [0.6, 0.3, 0.05, 0.05]

# Loan Tenure Options (months)
LOAN_TENURE_OPTIONS = [12, 24, 36, 48, 60, 72, 84, 96, 108, 120]

# CIBIL Score Ranges
CIBIL_CATEGORIES = {
    'Poor': (300, 550),
    'Average': (550, 650),
    'Good': (650, 750),
    'Excellent': (750, 900)
}

# Approval Threshold
APPROVAL_THRESHOLD = 0.6

# Model Parameters
MODEL_PARAMS = {
    'n_estimators': 100,
    'max_depth': 10,
    'random_state': 42,
    'test_size': 0.2
}

# Feature Columns for Model
NUMERIC_FEATURES = [
    'Age', 'Annual_Income_INR', 'Employment_Years', 'CIBIL_Score',
    'Existing_Loans', 'Loan_Amount_INR', 'Loan_Tenure_Months',
    'Interest_Rate', 'Dependents', 'DTI_Ratio'
]

CATEGORICAL_FEATURES = [
    'Employment_Type', 'City', 'Property_Type', 'Education', 'Marital_Status'
]

# Risk Weights for Approval Logic
RISK_WEIGHTS = {
    'cibil_score': 0.4,
    'dti_ratio': 0.25,
    'employment': 0.15,
    'income': 0.1,
    'existing_loans': 0.1
}