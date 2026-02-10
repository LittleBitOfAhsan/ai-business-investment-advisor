import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class FraudDetector:
    """
    Detects fraudulent business opportunities using Isolation Forest
    """
    
    def __init__(self, model_loader):
        self.model = model_loader.get_fraud_model()
        self.scaler = model_loader.get_fraud_scaler()
        self.feature_columns = model_loader.get_fraud_feature_columns()
        
        print("✅ Fraud Detector initialized")
    
    def extract_features(self, business_data):
        """
        Extract fraud detection features from business data
        
        Args:
            business_data (dict): Business information to analyze
        
        Returns:
            dict: Extracted features
        """
        
        features = {}
        
        # Feature 1: Promised ROI
        features['promised_roi'] = float(business_data.get('promised_roi', 0))
        
        # Feature 2: Average investment
        features['avg_loss_per_victim'] = float(business_data.get('investment', 0))
        features['investment_amount'] = float(business_data.get('investment', 0))
        
        # Feature 3: Red flag count (calculate from indicators)
        red_flag_count = 0
        if business_data.get('guaranteed_returns', False):
            red_flag_count += 1
        if business_data.get('upfront_payment_required', False):
            red_flag_count += 1
        if business_data.get('pressure_tactics', False):
            red_flag_count += 1
        if business_data.get('no_documentation', False):
            red_flag_count += 1
        if business_data.get('referral_focus', False):
            red_flag_count += 1
        if features['promised_roi'] > 0.5:
            red_flag_count += 1
        
        features['red_flag_count'] = red_flag_count
        
        # Feature 4: Victim count (0 for new businesses being evaluated)
        features['victim_count'] = 0
        
        # Feature 5: ROI to market ratio
        market_roi = 0.20
        if features['promised_roi'] > 0:
            features['roi_to_market_ratio'] = features['promised_roi'] / market_roi
        else:
            features['roi_to_market_ratio'] = 0
        
        # Feature 6-11: Binary fraud indicators
        features['has_guaranteed_returns'] = 1 if business_data.get('guaranteed_returns', False) else 0
        features['requires_upfront_payment'] = 1 if business_data.get('upfront_payment_required', False) else 0
        features['pressure_tactics'] = 1 if business_data.get('pressure_tactics', False) else 0
        features['no_documentation'] = 1 if business_data.get('no_documentation', False) else 0
        features['referral_focus'] = 1 if business_data.get('referral_focus', False) else 0
        features['too_good_returns'] = 1 if features['promised_roi'] > 0.5 else 0
        
        return features

    def detect_fraud(self, business_data):
        """
        Detect if a business opportunity is fraudulent
        
        Args:
            business_data (dict): Business information to analyze
        
        Returns:
            dict: Fraud detection results
        """
        
        # Extract features
        features = self.extract_features(business_data)
        
        # Create DataFrame with correct column order
        features_df = pd.DataFrame([features])[self.feature_columns]
        
        # Scale features
        features_scaled = self.scaler.transform(features_df)
        
        # Predict
        prediction = self.model.predict(features_scaled)[0]  # -1 = fraud, 1 = legitimate
        anomaly_score = self.model.score_samples(features_scaled)[0]
        
        # Convert to fraud probability (lower score = higher fraud risk)
        # Normalize score to 0-1 range
        fraud_probability = max(0, min(1, (-anomaly_score + 0.5) / 1.0))
        
        # Determine fraud risk level
        if fraud_probability > 0.7:
            fraud_risk = "High"
        elif fraud_probability > 0.4:
            fraud_risk = "Medium"
        else:
            fraud_risk = "Low"
        
        # Identify specific red flags
        red_flags = []
        if features['has_guaranteed_returns']:
            red_flags.append("Promises guaranteed returns")
        if features['requires_upfront_payment']:
            red_flags.append("Requires 100% upfront payment")
        if features['pressure_tactics']:
            red_flags.append("Uses high-pressure sales tactics")
        if features['no_documentation']:
            red_flags.append("Lacks proper documentation")
        if features['referral_focus']:
            red_flags.append("Focuses heavily on referrals/recruitment")
        if features['too_good_returns']:
            red_flags.append(f"Unrealistic ROI promised ({features['promised_roi']:.0%})")
        if features['roi_to_market_ratio'] > 3:
            red_flags.append(f"ROI is {features['roi_to_market_ratio']:.1f}x market average")
        
        return {
    'is_fraud': bool(prediction == -1),  # Convert to Python bool
    'fraud_risk': fraud_risk,
    'fraud_probability': float(fraud_probability),
    'anomaly_score': float(anomaly_score),
    'red_flags': red_flags,
    'red_flag_count': int(features['red_flag_count'])  # Convert to Python int
}

# Test
if __name__ == "__main__":
    from model_loader import ModelLoader
    
    loader = ModelLoader()
    detector = FraudDetector(loader)
    
    print("\n🧪 Testing Fraud Detector...")
    
    # Test Case 1: Legitimate business
    legitimate_business = {
        'investment': 2000000,
        'promised_roi': 0.25,
        'guaranteed_returns': False,
        'upfront_payment_required': False,
        'pressure_tactics': False,
        'no_documentation': False,
        'referral_focus': False
    }
    
    print("\n1. Testing Legitimate Business:")
    result1 = detector.detect_fraud(legitimate_business)
    print(f"   Fraud Risk: {result1['fraud_risk']}")
    print(f"   Fraud Probability: {result1['fraud_probability']:.1%}")
    print(f"   Red Flags: {result1['red_flag_count']}")
    
    # Test Case 2: Suspicious opportunity
    suspicious_business = {
        'investment': 5000000,
        'promised_roi': 2.0,  # 200% return!
        'guaranteed_returns': True,
        'upfront_payment_required': True,
        'pressure_tactics': True,
        'no_documentation': True,
        'referral_focus': False
    }
    
    print("\n2. Testing Suspicious Opportunity:")
    result2 = detector.detect_fraud(suspicious_business)
    print(f"   Fraud Risk: {result2['fraud_risk']}")
    print(f"   Fraud Probability: {result2['fraud_probability']:.1%}")
    print(f"   Red Flags Found:")
    for flag in result2['red_flags']:
        print(f"      - {flag}")
    
    print("\n✅ Fraud Detector test complete!")