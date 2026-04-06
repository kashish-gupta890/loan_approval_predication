# models/model_trainer.py

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import joblib
from utils.constants import *

class ModelTrainer:
    """Train and save machine learning models for loan prediction"""
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.label_encoders = {}
        self.feature_importance = None
        self.accuracy = None
        
    def prepare_features(self, df):
        """Prepare features for model training"""
        df_encoded = df.copy()
        
        # Encode categorical variables
        for col in CATEGORICAL_FEATURES:
            if col in df_encoded.columns:
                le = LabelEncoder()
                df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))
                self.label_encoders[col] = le
        
        # Prepare feature matrix
        X = df_encoded[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
        y = df_encoded['Approval_Status']
        
        return X, y
    
    def train(self, df, model_type='random_forest'):
        """Train the model"""
        # Prepare features
        X, y = self.prepare_features(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, 
            test_size=MODEL_PARAMS['test_size'], 
            random_state=MODEL_PARAMS['random_state'],
            stratify=y
        )
        
        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        if model_type == 'random_forest':
            self.model = RandomForestClassifier(
                n_estimators=MODEL_PARAMS['n_estimators'],
                max_depth=MODEL_PARAMS['max_depth'],
                random_state=MODEL_PARAMS['random_state']
            )
        else:
            self.model = LogisticRegression(random_state=MODEL_PARAMS['random_state'])
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        self.accuracy = accuracy_score(y_test, y_pred)
        
        # Store feature importance
        if model_type == 'random_forest':
            self.feature_importance = pd.DataFrame({
                'feature': NUMERIC_FEATURES + CATEGORICAL_FEATURES,
                'importance': self.model.feature_importances_
            }).sort_values('importance', ascending=False)
        
        # Print results
        print(f"Model trained successfully!")
        print(f"Accuracy: {self.accuracy:.3f}")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred))
        
        return self.model, self.accuracy
    
    def save_model(self, filepath='saved_models/loan_model.pkl'):
        """Save model and encoders"""
        model_artifacts = {
            'model': self.model,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_importance': self.feature_importance,
            'accuracy': self.accuracy
        }
        joblib.dump(model_artifacts, filepath)
        print(f"Model saved to {filepath}")
    
    def load_model(self, filepath='saved_models/loan_model.pkl'):
        """Load saved model"""
        model_artifacts = joblib.load(filepath)
        self.model = model_artifacts['model']
        self.scaler = model_artifacts['scaler']
        self.label_encoders = model_artifacts['label_encoders']
        self.feature_importance = model_artifacts['feature_importance']
        self.accuracy = model_artifacts['accuracy']
        print(f"Model loaded from {filepath}")
        return self.model