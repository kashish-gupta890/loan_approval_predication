# models/predictor.py

import pandas as pd
import numpy as np
from utils.constants import *

class LoanPredictor:
    """Make predictions using trained model"""
    
    def __init__(self, model, scaler, label_encoders):
        self.model = model
        self.scaler = scaler
        self.label_encoders = label_encoders
    
    def predict(self, user_input):
        """Make prediction for single application"""
        # Create dataframe from input
        input_df = pd.DataFrame([user_input])
        
        # Encode categorical variables
        for col in CATEGORICAL_FEATURES:
            if col in input_df.columns:
                if user_input[col] in self.label_encoders[col].classes_:
                    input_df[col] = self.label_encoders[col].transform([user_input[col]])[0]
                else:
                    # Use most frequent category if not found
                    input_df[col] = self.label_encoders[col].transform([self.label_encoders[col].classes_[0]])[0]
        
        # Prepare features
        X_input = input_df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
        
        # Scale features
        X_scaled = self.scaler.transform(X_input)
        
        # Predict
        prediction = self.model.predict(X_scaled)[0]
        probability = self.model.predict_proba(X_scaled)[0]
        
        return prediction, probability
    
    def predict_batch(self, applications_df):
        """Make predictions for multiple applications"""
        predictions = []
        probabilities = []
        
        for _, application in applications_df.iterrows():
            pred, prob = self.predict(application.to_dict())
            predictions.append(pred)
            probabilities.append(prob)
        
        return predictions, probabilities
    
    def get_prediction_explanation(self, user_input, prediction, probability):
        """Generate explanation for prediction"""
        explanation = {
            'decision': 'Approved' if prediction == 1 else 'Rejected',
            'confidence': f"{probability[1 if prediction == 1 else 0]*100:.1f}%",
            'factors': []
        }
        
        # Analyze key factors
        if user_input['CIBIL_Score'] < 650:
            explanation['factors'].append({
                'factor': 'CIBIL Score',
                'value': user_input['CIBIL_Score'],
                'impact': 'Negative',
                'recommendation': 'Improve credit score'
            })
        elif user_input['CIBIL_Score'] > 750:
            explanation['factors'].append({
                'factor': 'CIBIL Score',
                'value': user_input['CIBIL_Score'],
                'impact': 'Positive',
                'recommendation': 'Maintain good score'
            })
        
        if user_input.get('DTI_Ratio', 0) > 0.5:
            explanation['factors'].append({
                'factor': 'Debt-to-Income Ratio',
                'value': f"{user_input['DTI_Ratio']:.2f}",
                'impact': 'Negative',
                'recommendation': 'Reduce existing debt'
            })
        
        if user_input.get('Existing_Loans', 0) > 2:
            explanation['factors'].append({
                'factor': 'Existing Loans',
                'value': user_input['Existing_Loans'],
                'impact': 'Negative',
                'recommendation': 'Close small loans first'
            })
        
        return explanation