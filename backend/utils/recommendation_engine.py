import pandas as pd
import numpy as np
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class RecommendationEngine:
    """
    Generates business recommendations using the trained ML model
    """
    
    def __init__(self, model_loader):
        self.model = model_loader.get_recommendation_model()
        self.feature_columns = model_loader.get_feature_columns()
        self.businesses_df = model_loader.get_businesses_data()
        self.label_encoders = model_loader.get_label_encoders()
        
        print("✅ Recommendation Engine initialized")
        print(f"   Model expects {len(self.feature_columns)} features")
    
    def get_recommendations(self, user_profile):
        """
        Get top business recommendations for a user
        
        Args:
            user_profile (dict): {
                'investment': float,
                'risk_tolerance': int (0=Low, 1=Medium, 2=High),
                'experience': int (years),
                'skills_count': int
            }
        
        Returns:
            list: Top 5 recommended businesses with compatibility scores
        """
        
        # Extract user features
        user_investment = float(user_profile.get('investment', 0))
        user_risk = int(user_profile.get('risk_tolerance', 1))
        user_experience = int(user_profile.get('experience', 0))
        user_skills_count = int(user_profile.get('skills_count', 2))
        
        recommendations = []
        
        # Evaluate each business
        for idx, business in self.businesses_df.iterrows():
            try:
                # Calculate investment midpoint
                investment_midpoint = (business['min_investment'] + business['max_investment']) / 2
                
                # Calculate engineered features
                # Feature 1: Investment match score
                investment_diff = abs(user_investment - investment_midpoint)
                investment_match = 1 - (investment_diff / max(user_investment, investment_midpoint))
                investment_match = max(0, min(1, investment_match))  # Clip to 0-1 range
                
                # Feature 2: Risk alignment
                risk_diff = abs(user_risk - business['risk_encoded'])
                risk_alignment = 1 - (risk_diff / 2.0)  # Max diff is 2, so normalize
                
                # Feature 3: Experience adequacy
                required_experience = business['risk_encoded'] * 2  # Low=0, Medium=2, High=4 years
                experience_adequacy = 1 if user_experience >= required_experience else 0
                
                # Feature 4: Investment ratio
                if business['min_investment'] > 0:
                    investment_ratio = user_investment / business['min_investment']
                else:
                    investment_ratio = 1.0
                
                # Feature 5: ROI category
                roi = business['roi_annual']
                if roi <= 0.1:
                    roi_category = 0
                elif roi <= 0.2:
                    roi_category = 1
                elif roi <= 0.3:
                    roi_category = 2
                else:
                    roi_category = 3
                
                # Create feature DataFrame with ALL 16 features in correct order
                features = pd.DataFrame([{
                    'user_investment': user_investment,
                    'user_risk_tolerance': user_risk,
                    'user_experience': user_experience,
                    'user_skills_count': user_skills_count,
                    'business_min_investment': business['min_investment'],
                    'business_max_investment': business['max_investment'],
                    'business_category': business['category_encoded'],
                    'business_risk': business['risk_encoded'],
                    'business_profit_margin': business['profit_margin'],
                    'business_roi': business['roi_annual'],
                    'business_breakeven': business['breakeven_months'],
                    'investment_match_score': investment_match,
                    'risk_alignment': risk_alignment,
                    'experience_adequacy': experience_adequacy,
                    'investment_ratio': investment_ratio,
                    'roi_category': roi_category
                }])
                
                # Ensure columns are in the same order as model expects
                features = features[self.feature_columns]
                
                # Get compatibility probability
                compatibility_proba = self.model.predict_proba(features)[0][1]
                
            except Exception as e:
                print(f"Error processing business {idx}: {e}")
                compatibility_proba = 0.5  # Default to 50% if error
            
            # Build recommendation object
            recommendation = {
                'business_id': int(idx),
                'business_name': business['business_name'],
                'category': business['category'],
                'investment_range': f"PKR {business['min_investment']:,.0f} - {business['max_investment']:,.0f}",
                'min_investment': float(business['min_investment']),
                'max_investment': float(business['max_investment']),
                'monthly_revenue': float(business['monthly_revenue']),
                'monthly_costs': float(business['monthly_costs']),
                'profit_margin': float(business['profit_margin']),
                'roi_annual': float(business['roi_annual']),
                'breakeven_months': int(business['breakeven_months']),
                'risk_level': business['risk_level'],
                'compatibility_score': float(compatibility_proba),
                'description': business.get('description', 'No description available')
            }
            
            recommendations.append(recommendation)
        
        # Sort by compatibility score (highest first)
        recommendations.sort(key=lambda x: x['compatibility_score'], reverse=True)
        
        # Return top 5
        return recommendations[:5]
    
    def get_business_details(self, business_id):
        """Get detailed information about a specific business"""
        
        try:
            business = self.businesses_df.iloc[business_id]
            
            return {
                'success': True,
                'business': {
                    'id': int(business_id),
                    'name': business['business_name'],
                    'category': business['category'],
                    'description': business.get('description', 'No description available'),
                    'investment': {
                        'minimum': float(business['min_investment']),
                        'maximum': float(business['max_investment']),
                        'midpoint': float(business['investment_midpoint'])
                    },
                    'revenue': {
                        'monthly': float(business['monthly_revenue'])
                    },
                    'costs': {
                        'monthly': float(business['monthly_costs'])
                    },
                    'profit_margin': float(business['profit_margin']),
                    'roi_annual': float(business['roi_annual']),
                    'breakeven_months': int(business['breakeven_months']),
                    'risk_level': business['risk_level'],
                    'skills_required': business.get('skills_required', ''),
                    'location_type': business.get('location_type', ''),
                    'competition_level': business.get('competition_level', '')
                }
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

# Test
if __name__ == "__main__":
    from model_loader import ModelLoader
    
    loader = ModelLoader()
    engine = RecommendationEngine(loader)
    
    # Test user profile
    test_user = {
        'investment': 2000000,
        'risk_tolerance': 1,
        'experience': 3,
        'skills_count': 3
    }
    
    print("\n🧪 Testing Recommendation Engine...")
    print(f"User Profile: {test_user}")
    
    recommendations = engine.get_recommendations(test_user)
    
    print(f"\n✅ Top 5 Recommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"\n{i}. {rec['business_name']}")
        print(f"   Category: {rec['category']}")
        print(f"   Investment: {rec['investment_range']}")
        print(f"   ROI: {rec['roi_annual']:.1%}")
        print(f"   Compatibility: {rec['compatibility_score']:.1%}")
    
    print("\n✅ Recommendation Engine test complete!")