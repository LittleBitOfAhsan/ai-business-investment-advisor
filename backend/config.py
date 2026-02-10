import os

# Base directory
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
PROJECT_ROOT = os.path.dirname(BASE_DIR)

# Paths
MODELS_DIR = os.path.join(PROJECT_ROOT, 'models')
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')

# Model file paths
RECOMMENDATION_MODEL_PATH = os.path.join(MODELS_DIR, 'recommendation_model.pkl')
FRAUD_MODEL_PATH = os.path.join(MODELS_DIR, 'fraud_detection_model.pkl')
FRAUD_SCALER_PATH = os.path.join(MODELS_DIR, 'fraud_scaler.pkl')

# Label encoders
LABEL_ENCODER_CATEGORY_PATH = os.path.join(MODELS_DIR, 'label_encoder_category.pkl')
LABEL_ENCODER_RISK_PATH = os.path.join(MODELS_DIR, 'label_encoder_risk.pkl')

# Feature columns
FEATURE_COLUMNS_PATH = os.path.join(MODELS_DIR, 'feature_columns.pkl')
FRAUD_FEATURE_COLUMNS_PATH = os.path.join(MODELS_DIR, 'fraud_feature_columns.pkl')

# Data paths
BUSINESSES_DATA_PATH = os.path.join(DATA_DIR, 'processed', 'businesses_preprocessed.csv')
FRAUD_DATA_PATH = os.path.join(DATA_DIR, 'raw', 'fraud_cases_mannual.csv')

# Flask configuration
DEBUG = True
HOST = '0.0.0.0'
PORT = 5000

# CORS settings
CORS_ORIGINS = ['http://localhost:3000', 'http://localhost:5000']

print("✅ Configuration loaded successfully!")
print(f"   Models directory: {MODELS_DIR}")
print(f"   Data directory: {DATA_DIR}")

# Authentication configuration
SECRET_KEY = 'dev-secret-key-ai-business-advisor-2024'
JWT_SECRET_KEY = 'jwt-secret-ai-business-advisor-2024'

# Database configuration
SQLALCHEMY_DATABASE_URI = 'sqlite:///business_advisor.db'  # SQLite database
SQLALCHEMY_TRACK_MODIFICATIONS = False

print("✅ Authentication configuration loaded")