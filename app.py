# app.py - Main Streamlit Application

import streamlit as st
import pandas as pd
import os
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.data_generator import LoanDataGenerator
from data.data_cleaner import DataCleaner
from models.model_trainer import ModelTrainer
from pages.dashboard import show_dashboard
from pages.prediction import show_prediction
from pages.tips import show_tips
from pages.data_explorer import show_data_explorer

# Load custom CSS
def load_css():
    """Load custom CSS styles"""
    try:
        with open('assets/style.css', 'r') as f:
            css = f.read()
            st.markdown(f'<style>{css}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        # Use default styling if CSS file not found
        st.markdown("""
        <style>
        .main-header {
            font-size: 2rem;
            color: #1E88E5;
            text-align: center;
            padding: 1rem;
        }
        </style>
        """, unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    """Initialize session state variables"""
    if 'data_generated' not in st.session_state:
        st.session_state.data_generated = False
    if 'model_trained' not in st.session_state:
        st.session_state.model_trained = False
    if 'data' not in st.session_state:
        st.session_state.data = None
    if 'model' not in st.session_state:
        st.session_state.model = None
    if 'scaler' not in st.session_state:
        st.session_state.scaler = None
    if 'encoders' not in st.session_state:
        st.session_state.encoders = None
    if 'accuracy' not in st.session_state:
        st.session_state.accuracy = None

# Generate and clean data
@st.cache_resource
def generate_and_clean_data(n_samples=5000):
    """Generate synthetic data and clean it"""
    generator = LoanDataGenerator()
    cleaner = DataCleaner()
    
    # Generate raw data
    raw_data = generator.generate(n_samples)
    
    # Clean data
    cleaned_data = cleaner.clean(raw_data)
    
    return cleaned_data, cleaner.get_cleaning_report()

# Train model
@st.cache_resource
def train_loan_model(df):
    """Train the loan approval model"""
    trainer = ModelTrainer()
    model, accuracy = trainer.train(df, model_type='random_forest')
    
    # Save model artifacts
    trainer.save_model('saved_models/loan_model.pkl')
    
    return trainer.model, trainer.scaler, trainer.label_encoders, accuracy

def main():
    """Main application entry point"""
    
    # Page configuration
    st.set_page_config(
        page_title="Loan Approval Predictor - India",
        page_icon="💰",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Load CSS
    load_css()
    
    # Initialize session state
    init_session_state()
    
    # Header
    st.markdown('<h1 class="main-header">🏦 Loan Approval Prediction System - India</h1>', 
                unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.markdown("## 📊 Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["📈 Dashboard", "🔮 Predict Loan", "💡 Approval Tips", "📊 Data Explorer"]
    )
    
    # Data generation info
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ℹ️ About")
    st.sidebar.info(
        "This system uses machine learning to predict loan approval chances "
        "based on Indian financial data. The model considers CIBIL score, "
        "DTI ratio, employment history, and other key factors."
    )
    
    # Generate data if not already done
    if not st.session_state.data_generated:
        with st.spinner('Generating synthetic Indian loan data...'):
            st.session_state.data, cleaning_report = generate_and_clean_data(5000)
            st.session_state.data_generated = True
            st.success(f"✅ Data generated successfully! {len(st.session_state.data)} records created.")
    
    # Train model if not already done
    if not st.session_state.model_trained and st.session_state.data is not None:
        with st.spinner('Training prediction model...'):
            model, scaler, encoders, accuracy = train_loan_model(st.session_state.data)
            st.session_state.model = model
            st.session_state.scaler = scaler
            st.session_state.encoders = encoders
            st.session_state.accuracy = accuracy
            st.session_state.model_trained = True
            st.success(f"✅ Model trained successfully! Accuracy: {accuracy:.2%}")
    
    # Page routing
    if page == "📈 Dashboard":
        if st.session_state.data is not None:
            show_dashboard(st.session_state.data, st.session_state.accuracy)
        else:
            st.warning("Please wait for data generation...")
    
    elif page == "🔮 Predict Loan":
        if st.session_state.model_trained:
            show_prediction(
                st.session_state.model,
                st.session_state.scaler,
                st.session_state.encoders
            )
        else:
            st.warning("Model is being trained. Please wait or refresh the page...")
    
    elif page == "💡 Approval Tips":
        show_tips()
    
    elif page == "📊 Data Explorer":
        if st.session_state.data is not None:
            show_data_explorer(st.session_state.data)
        else:
            st.warning("Please wait for data generation...")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: gray;'>© 2024 Loan Approval Prediction System | Built for Indian Financial Market</p>",
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()