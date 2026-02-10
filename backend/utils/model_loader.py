import joblib
import pandas as pd
import os
import sys

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import *

class ModelLoader:
    """
    Loads all ML models and data needed for the application
    """
    
    def __init__(self):
        self.recommendation_model = None
        self.fraud_model = None
        self.fraud_scaler = None
        self.feature_columns = None
        self.fraud_feature_columns = None
        self.label_encoder_category = None
        self.label_encoder_risk = None
        self.businesses_df = None
        self.fraud_cases_df = None
        
        print("\n" + "="*70)
        print("LOADING ML MODELS AND DATA")
        print("="*70)
        
        self._load_all()
    
    def _load_all(self):
        """Load all models and data"""
        
        # 1. Load Recommendation Model
        try:
            self.recommendation_model = joblib.load(RECOMMENDATION_MODEL_PATH)
            print("✅ Recommendation model loaded")
        except Exception as e:
            print(f"❌ Failed to load recommendation model: {e}")
        
        # 2. Load Fraud Detection Model
        try:
            self.fraud_model = joblib.load(FRAUD_MODEL_PATH)
            print("✅ Fraud detection model loaded")
        except Exception as e:
            print(f"❌ Failed to load fraud model: {e}")
        
        # 3. Load Fraud Scaler
        try:
            self.fraud_scaler = joblib.load(FRAUD_SCALER_PATH)
            print("✅ Fraud scaler loaded")
        except Exception as e:
            print(f"❌ Failed to load fraud scaler: {e}")
        
        # 4. Load Feature Columns
        try:
            self.feature_columns = joblib.load(FEATURE_COLUMNS_PATH)
            print(f"✅ Recommendation features loaded ({len(self.feature_columns)} features)")
        except Exception as e:
            print(f"❌ Failed to load feature columns: {e}")
        
        # 5. Load Fraud Feature Columns
        try:
            self.fraud_feature_columns = joblib.load(FRAUD_FEATURE_COLUMNS_PATH)
            print(f"✅ Fraud detection features loaded ({len(self.fraud_feature_columns)} features)")
        except Exception as e:
            print(f"❌ Failed to load fraud feature columns: {e}")
        
        # 6. Load Label Encoders
        try:
            self.label_encoder_category = joblib.load(LABEL_ENCODER_CATEGORY_PATH)
            self.label_encoder_risk = joblib.load(LABEL_ENCODER_RISK_PATH)
            print("✅ Label encoders loaded")
        except Exception as e:
            print(f"❌ Failed to load label encoders: {e}")
        
        # 7. Load Business Data
        try:
            self.businesses_df = pd.read_csv(BUSINESSES_DATA_PATH)
            print(f"✅ Business data loaded ({len(self.businesses_df)} businesses)")
        except Exception as e:
            print(f"❌ Failed to load business data: {e}")
        
        # 8. Load Fraud Cases Data
        try:
            self.fraud_cases_df = pd.read_csv(FRAUD_DATA_PATH)
            print(f"✅ Fraud cases loaded ({len(self.fraud_cases_df)} cases)")
        except Exception as e:
            print(f"❌ Failed to load fraud cases: {e}")
        
        print("="*70)
        print("✅ ALL MODELS AND DATA LOADED SUCCESSFULLY!")
        print("="*70 + "\n")
    
    def get_recommendation_model(self):
        return self.recommendation_model
    
    def get_fraud_model(self):
        return self.fraud_model
    
    def get_fraud_scaler(self):
        return self.fraud_scaler
    
    def get_feature_columns(self):
        return self.feature_columns
    
    def get_fraud_feature_columns(self):
        return self.fraud_feature_columns
    
    def get_businesses_data(self):
        return self.businesses_df
    
    def get_fraud_cases_data(self):
        return self.fraud_cases_df
    
    def get_label_encoders(self):
        return {
            'category': self.label_encoder_category,
            'risk': self.label_encoder_risk
        }

# Test the loader
if __name__ == "__main__":
    loader = ModelLoader()
    print("\n🧪 Testing Model Loader...")
    print(f"Recommendation model type: {type(loader.get_recommendation_model())}")
    print(f"Fraud model type: {type(loader.get_fraud_model())}")
    print(f"Total businesses loaded: {len(loader.get_businesses_data())}")
    print(f"Total fraud cases loaded: {len(loader.get_fraud_cases_data())}")
    print("\n✅ Model Loader test complete!")