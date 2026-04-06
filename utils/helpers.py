# utils/helpers.py

import pandas as pd
import numpy as np

def calculate_emi(principal, rate, tenure_months):
    """Calculate EMI for a loan"""
    monthly_rate = rate / 12 / 100
    if monthly_rate == 0:
        return principal / tenure_months
    emi = principal * monthly_rate * (1 + monthly_rate)**tenure_months / ((1 + monthly_rate)**tenure_months - 1)
    return emi

def calculate_dti_ratio(emi, monthly_income):
    """Calculate Debt-to-Income ratio"""
    if monthly_income > 0:
        return emi / monthly_income
    return 1.0

def categorize_cibil(score):
    """Categorize CIBIL score"""
    if score < 550:
        return 'Poor'
    elif score < 650:
        return 'Average'
    elif score < 750:
        return 'Good'
    else:
        return 'Excellent'

def calculate_approval_score(row):
    """Calculate loan approval score based on multiple factors"""
    # CIBIL score component
    cibil_component = (row['CIBIL_Score'] - 300) / 600
    
    # DTI component
    dti_component = 1 - row['DTI_Ratio']
    
    # Employment component
    emp_component = 0.15
    if row['Employment_Type'] == 'Government':
        emp_component = 0.3
    elif row['Employment_Type'] == 'Salaried':
        emp_component = 0.25
    elif row['Employment_Type'] == 'Business':
        emp_component = 0.2
    
    emp_component += min(row['Employment_Years'] / 20, 0.2)
    
    # Income component
    income_component = min(row['Annual_Income_INR'] / 200000, 0.2)
    
    # Existing loans penalty
    loan_penalty = max(0, row['Existing_Loans'] * 0.1)
    
    # Final score
    score = (cibil_component * 0.4 + 
             dti_component * 0.25 + 
             emp_component * 0.15 + 
             income_component * 0.1 - 
             loan_penalty * 0.1)
    
    return np.clip(score, 0, 1)

def get_approval_tips(cibil_score, dti_ratio, existing_loans, employment_years):
    """Generate personalized tips to improve loan approval chances"""
    tips = []
    
    if cibil_score < 650:
        tips.append({
            'priority': 'High',
            'area': 'CIBIL Score',
            'tip': 'Improve your CIBIL score by paying credit card bills on time and reducing outstanding debt',
            'impact': 'Very High',
            'action_items': [
                'Pay all bills before due date',
                'Keep credit utilization below 30%',
                'Avoid multiple credit inquiries'
            ]
        })
    elif cibil_score < 750:
        tips.append({
            'priority': 'Medium',
            'area': 'CIBIL Score',
            'tip': 'Maintain good credit utilization ratio and avoid multiple credit inquiries',
            'impact': 'High',
            'action_items': [
                'Monitor credit report regularly',
                'Maintain healthy credit mix',
                'Avoid closing old credit accounts'
            ]
        })
    
    if dti_ratio > 0.5:
        tips.append({
            'priority': 'High',
            'area': 'Debt-to-Income Ratio',
            'tip': 'Reduce existing debt obligations or increase income through additional sources',
            'impact': 'High',
            'action_items': [
                'Pay off small loans first',
                'Consider debt consolidation',
                'Look for additional income sources'
            ]
        })
    
    if existing_loans > 2:
        tips.append({
            'priority': 'High',
            'area': 'Existing Loans',
            'tip': f'Close or consolidate {existing_loans} existing loans before applying for new credit',
            'impact': 'High',
            'action_items': [
                'Prioritize high-interest loans',
                'Consider loan balance transfer',
                'Avoid new loan applications'
            ]
        })
    
    if employment_years < 2:
        tips.append({
            'priority': 'Medium',
            'area': 'Employment Stability',
            'tip': 'Consider waiting until you have 2+ years of stable employment history',
            'impact': 'Medium',
            'action_items': [
                'Build stable work history',
                'Show consistent income proof',
                'Maintain employment records'
            ]
        })
    
    # General tips
    tips.append({
        'priority': 'Medium',
        'area': 'Documentation',
        'tip': 'Ensure all documents (ITR, bank statements, identity proof) are complete and up-to-date',
        'impact': 'Medium',
        'action_items': [
            'Keep 3 years of ITR filings',
            'Maintain 6 months of bank statements',
            'Update identity proofs regularly'
        ]
    })
    
    tips.append({
        'priority': 'Low',
        'area': 'Loan Amount',
        'tip': 'Consider applying for a slightly lower loan amount to improve approval chances',
        'impact': 'Low',
        'action_items': [
            'Calculate exact requirement',
            'Consider higher down payment',
            'Compare with income multiples'
        ]
    })
    
    return tips