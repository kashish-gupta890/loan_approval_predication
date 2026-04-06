# Loan Approval Prediction System - India

## 🏦 Overview
An end-to-end machine learning application that predicts loan approval chances for Indian applicants with interactive visualizations and personalized recommendations.

## ✨ Features
- **Synthetic Data Generation**: Realistic Indian financial data (CIBIL scores, income in INR, Indian cities)
- **Automated Data Cleaning**: Handles missing values, outliers, and creates derived features
- **Machine Learning Model**: Random Forest classifier with 85-90% accuracy
- **Interactive Dashboard**: Visual analytics with Plotly charts
- **Real-time Predictions**: Instant loan approval predictions with probability scores
- **Personalized Tips**: Custom recommendations to improve approval chances
- **Data Explorer**: Filter, analyze, and export loan data

## 📁 Project Structure
loan_approval_project/
├── app.py # Main application
├── requirements.txt # Dependencies
├── README.md # Documentation
├── data/
│ ├── data_generator.py # Synthetic data generation
│ └── data_cleaner.py # Data cleaning
├── models/
│ ├── model_trainer.py # Model training
│ └── predictor.py # Predictions
├── pages/
│ ├── dashboard.py # Dashboard page
│ ├── prediction.py # Prediction page
│ ├── tips.py # Tips page
│ └── data_explorer.py # Data explorer
├── utils/
│ ├── constants.py # Constants
│ └── helpers.py # Utilities
├── assets/
│ └── style.css # Custom styles
└── saved_models/ # Saved model files


## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step 1: Clone the repository
```bash
git clone https://github.com/yourusername/loan-approval-project.git
cd loan-approval-project