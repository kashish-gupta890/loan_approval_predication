# data/data_generator.py

import pandas as pd
import numpy as np
from utils.constants import *
from utils.helpers import calculate_emi, calculate_approval_score

class LoanDataGenerator:
    """Generates synthetic loan application data for Indian market"""
    
    def __init__(self, random_seed=42):
        self.random_seed = random_seed
        np.random.seed(random_seed)
    
    def generate(self, n_samples=5000):
        """Generate synthetic loan data"""
        
        # Basic demographics
        age = np.random.randint(18, 65, n_samples)
        
        # Income (INR) - Gamma distribution for realistic skew
        income = np.random.gamma(2, 20000, n_samples) + 20000
        income = np.clip(income, 15000, 500000)
        
        # Employment
        employment = np.random.choice(
            EMPLOYMENT_TYPES, n_samples, 
            p=EMPLOYMENT_PROBS
        )
        employment_years = np.random.exponential(5, n_samples)
        employment_years = np.clip(employment_years, 0, 40)
        
        # CIBIL Score
        cibil = np.random.normal(720, 80, n_samples)
        cibil = np.clip(cibil, 300, 900)
        
        # Existing loans
        existing_loans = np.random.poisson(0.5, n_samples)
        existing_loans = np.clip(existing_loans, 0, 5)
        
        # Loan details
        loan_amount = np.random.gamma(2, 100000, n_samples) + 50000
        loan_amount = np.clip(loan_amount, 50000, 2000000)
        loan_tenure = np.random.choice(LOAN_TENURE_OPTIONS, n_samples)
        interest_rate = np.random.normal(10.5, 2, n_samples)
        interest_rate = np.clip(interest_rate, 6, 24)
        
        # Location and other details
        city = np.random.choice(INDIAN_CITIES, n_samples)
        property_type = np.random.choice(PROPERTY_TYPES, n_samples, p=PROPERTY_PROBS)
        education = np.random.choice(EDUCATION_LEVELS, n_samples, p=EDUCATION_PROBS)
        marital_status = np.random.choice(MARITAL_STATUS, n_samples, p=MARITAL_PROBS)
        dependents = np.random.choice([0, 1, 2, 3, 4], n_samples, p=[0.3, 0.35, 0.2, 0.1, 0.05])
        
        # Financial calculations
        monthly_expenses = income * np.random.uniform(0.3, 0.7, n_samples)
        emi = calculate_emi(loan_amount, interest_rate, loan_tenure)
        emi = np.nan_to_num(emi, 0)
        
        dti_ratio = (emi + monthly_expenses * 0.5) / (income/12)
        dti_ratio = np.clip(dti_ratio, 0, 1)
        
        # Create DataFrame
        df = pd.DataFrame({
            'Applicant_ID': [f'IND{str(i).zfill(6)}' for i in range(n_samples)],
            'Age': age,
            'Annual_Income_INR': income.astype(int),
            'Employment_Type': employment,
            'Employment_Years': np.round(employment_years, 1),
            'CIBIL_Score': np.round(cibil, 0),
            'Existing_Loans': existing_loans,
            'Loan_Amount_INR': loan_amount.astype(int),
            'Loan_Tenure_Months': loan_tenure,
            'Interest_Rate': np.round(interest_rate, 2),
            'City': city,
            'Property_Type': property_type,
            'Education': education,
            'Marital_Status': marital_status,
            'Dependents': dependents,
            'Monthly_Expenses_INR': monthly_expenses.astype(int),
            'EMI_INR': emi.astype(int),
            'DTI_Ratio': np.round(dti_ratio, 3)
        })
        
        # Calculate approval status
        approval_scores = df.apply(calculate_approval_score, axis=1)
        approval_status = (approval_scores > APPROVAL_THRESHOLD).astype(int)
        
        # Add realistic exceptions
        # High CIBIL but high DTI
        high_cibil_high_dti = (df['CIBIL_Score'] > 750) & (df['DTI_Ratio'] > 0.6)
        n_exceptions = sum(high_cibil_high_dti)
        if n_exceptions > 0:
            approval_status[high_cibil_high_dti] = np.random.choice(
                [0, 1], size=n_exceptions, p=[0.4, 0.6]
            )
        
        # Low CIBIL but low DTI
        low_cibil_low_dti = (df['CIBIL_Score'] < 600) & (df['DTI_Ratio'] < 0.3)
        n_exceptions = sum(low_cibil_low_dti)
        if n_exceptions > 0:
            approval_status[low_cibil_low_dti] = np.random.choice(
                [0, 1], size=n_exceptions, p=[0.6, 0.4]
            )
        
        df['Approval_Status'] = approval_status
        
        return df
    
    def save_to_csv(self, df, filepath='data/raw_loan_data.csv'):
        """Save generated data to CSV"""
        df.to_csv(filepath, index=False)
        print(f"Data saved to {filepath}")