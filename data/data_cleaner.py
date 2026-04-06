# data/data_cleaner.py

import pandas as pd
import numpy as np
from utils.constants import *
from utils.helpers import categorize_cibil

class DataCleaner:
    """Clean and preprocess loan data"""
    
    def __init__(self):
        self.cleaned_data = None
    
    def clean(self, df):
        """Main cleaning pipeline"""
        df_clean = df.copy()
        
        # Remove duplicates
        df_clean = self._remove_duplicates(df_clean)
        
        # Handle missing values
        df_clean = self._handle_missing_values(df_clean)
        
        # Remove outliers
        df_clean = self._remove_outliers(df_clean)
        
        # Create derived features
        df_clean = self._create_derived_features(df_clean)
        
        # Validate data
        df_clean = self._validate_data(df_clean)
        
        self.cleaned_data = df_clean
        return df_clean
    
    def _remove_duplicates(self, df):
        """Remove duplicate records"""
        initial_count = len(df)
        df_clean = df.drop_duplicates(subset=['Applicant_ID'])
        removed_count = initial_count - len(df_clean)
        if removed_count > 0:
            print(f"Removed {removed_count} duplicate records")
        return df_clean
    
    def _handle_missing_values(self, df):
        """Handle missing values in the dataset"""
        df_clean = df.copy()
        
        # Check for missing values
        missing_cols = df_clean.columns[df_clean.isnull().any()].tolist()
        
        if missing_cols:
            print(f"Found missing values in columns: {missing_cols}")
            
            # Numeric columns - fill with median
            numeric_cols = df_clean.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if df_clean[col].isnull().any():
                    df_clean[col] = df_clean[col].fillna(df_clean[col].median())
            
            # Categorical columns - fill with mode
            categorical_cols = df_clean.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                if df_clean[col].isnull().any():
                    df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0] if len(df_clean[col].mode()) > 0 else 'Unknown')
        
        return df_clean
    
    def _remove_outliers(self, df):
        """Remove outliers using IQR method"""
        df_clean = df.copy()
        
        outlier_columns = ['Annual_Income_INR', 'Loan_Amount_INR', 'CIBIL_Score']
        
        for col in outlier_columns:
            Q1 = df_clean[col].quantile(0.25)
            Q3 = df_clean[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            before_count = len(df_clean)
            df_clean = df_clean[(df_clean[col] >= lower_bound) & (df_clean[col] <= upper_bound)]
            removed = before_count - len(df_clean)
            
            if removed > 0:
                print(f"Removed {removed} outliers from {col}")
        
        return df_clean
    
    def _create_derived_features(self, df):
        """Create additional useful features"""
        df_clean = df.copy()
        
        # Income to Loan Ratio
        df_clean['Income_to_Loan_Ratio'] = df_clean['Annual_Income_INR'] / df_clean['Loan_Amount_INR']
        
        # EMI to Income Ratio
        df_clean['EMI_to_Income_Ratio'] = df_clean['EMI_INR'] / (df_clean['Annual_Income_INR'] / 12)
        
        # CIBIL Category
        df_clean['CIBIL_Category'] = df_clean['CIBIL_Score'].apply(categorize_cibil)
        
        # Risk Score (inverse of approval probability)
        df_clean['Risk_Score'] = 1 - (df_clean['CIBIL_Score'] / 900 + (1 - df_clean['DTI_Ratio'])) / 2
        
        # Age Group
        df_clean['Age_Group'] = pd.cut(df_clean['Age'], 
                                       bins=[0, 25, 35, 45, 55, 100],
                                       labels=['18-25', '26-35', '36-45', '46-55', '55+'])
        
        return df_clean
    
    def _validate_data(self, df):
        """Validate data ranges and types"""
        df_clean = df.copy()
        
        # Validate CIBIL score range
        df_clean['CIBIL_Score'] = df_clean['CIBIL_Score'].clip(300, 900)
        
        # Validate DTI ratio
        df_clean['DTI_Ratio'] = df_clean['DTI_Ratio'].clip(0, 1)
        
        # Validate age
        df_clean['Age'] = df_clean['Age'].clip(18, 65)
        
        # Validate income
        df_clean['Annual_Income_INR'] = df_clean['Annual_Income_INR'].clip(0, None)
        
        return df_clean
    
    def get_cleaning_report(self):
        """Generate a report of the cleaning process"""
        if self.cleaned_data is None:
            return "No data has been cleaned yet"
        
        report = {
            'total_records': len(self.cleaned_data),
            'missing_values': self.cleaned_data.isnull().sum().to_dict(),
            'data_types': self.cleaned_data.dtypes.to_dict(),
            'feature_summary': self.cleaned_data.describe().to_dict()
        }
        
        return report