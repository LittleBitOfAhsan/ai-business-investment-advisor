from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import *
from models import db, bcrypt, User, SearchHistory
from auth_routes import auth_bp
from utils.model_loader import ModelLoader
from utils.recommendation_engine import RecommendationEngine
from utils.fraud_detector import FraudDetector
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = SECRET_KEY
app.config['JWT_SECRET_KEY'] = JWT_SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = SQLALCHEMY_TRACK_MODIFICATIONS

# Initialize extensions
CORS(app, resources={r"/api/*": {"origins": CORS_ORIGINS}})
db.init_app(app)
bcrypt.init_app(app)
jwt = JWTManager(app)

# Register authentication blueprint
app.register_blueprint(auth_bp, url_prefix='/api/auth')

# Load models and initialize engines
print("\n" + "="*70)
print("INITIALIZING AI BUSINESS ADVISOR API")
print("="*70)

model_loader = ModelLoader()
recommendation_engine = RecommendationEngine(model_loader)
fraud_detector = FraudDetector(model_loader)

print("\n" + "="*70)
print("✅ API READY TO SERVE REQUESTS")
print("="*70 + "\n")

# Create database tables
with app.app_context():
    db.create_all()
    print("✅ Database tables created")

# ============================================================================
# PUBLIC ROUTES (No Authentication Required)
# ============================================================================

@app.route('/', methods=['GET'])
def home():
    """API home endpoint"""
    return jsonify({
        "message": "AI Business Investment Advisor API",
        "version": "2.0",
        "status": "running",
        "authentication": "JWT required for protected endpoints",
        "endpoints": {
            "public": {
                "/": "API information",
                "/api/auth/register": "Register new user",
                "/api/auth/login": "Login user",
                "/api/stats": "Get system statistics"
            },
            "protected": {
                "/api/recommend": "Get recommendations (requires login)",
                "/api/business/<id>": "Get business details (requires login)",
                "/api/fraud-check": "Check fraud risk (requires login)",
                "/api/auth/profile": "Get/update user profile",
                "/api/auth/history": "Get search history"
            }
        }
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics (public)"""
    try:
        businesses_df = model_loader.get_businesses_data()
        fraud_cases_df = model_loader.get_fraud_cases_data()
        total_users = User.query.count()
        
        return jsonify({
            "success": True,
            "statistics": {
                "total_businesses": len(businesses_df),
                "total_fraud_cases": len(fraud_cases_df),
                "total_users": total_users,
                "categories": businesses_df['category'].value_counts().to_dict(),
                "risk_distribution": businesses_df['risk_level'].value_counts().to_dict(),
                "avg_investment": float(businesses_df['investment_midpoint'].mean()),
                "avg_roi": float(businesses_df['roi_annual'].mean())
            }
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================================================
# PROTECTED ROUTES (Authentication Required)
# ============================================================================

@app.route('/api/recommend', methods=['POST'])
@jwt_required()
def get_recommendations():
    """Get personalized recommendations (requires authentication)"""
    try:
        current_user_id = int(get_jwt_identity())  # Convert string to int
        user = User.query.get(current_user_id)
        
        data = request.json
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        # Use user's saved profile or request data
        user_profile = {
            'investment': float(data.get('investment', user.investment_capacity or 0)),
            'risk_tolerance': int(data.get('risk_tolerance', user.risk_tolerance)),
            'experience': int(data.get('experience', user.experience_years)),
            'skills_count': int(data.get('skills_count', user.skills_count))
        }
        
        if user_profile['investment'] < 50000:
            return jsonify({"error": "Minimum investment should be PKR 50,000"}), 400
        
        # Get recommendations
        recommendations = recommendation_engine.get_recommendations(user_profile)
        
        # Add fraud assessment for legitimate businesses
        # All businesses in our database are pre-vetted legitimate opportunities
        for rec in recommendations:
        # Simple rule-based assessment for database businesses
            if rec['roi_annual'] > 0.5:  # Unrealistically high ROI (>50%)
                rec['fraud_risk'] = 'Medium'
                rec['fraud_probability'] = 0.35
            elif rec['roi_annual'] > 0.35:  # High but possible ROI
                 rec['fraud_risk'] = 'Low-Medium'
                 rec['fraud_probability'] = 0.20
            else:  # Normal ROI range
                rec['fraud_risk'] = 'Low'
                rec['fraud_probability'] = 0.10
        
        # Save to history
        if recommendations:
            top_rec = recommendations[0]
            history_entry = SearchHistory(
                user_id=current_user_id,
                investment=user_profile['investment'],
                risk_tolerance=user_profile['risk_tolerance'],
                experience=user_profile['experience'],
                recommended_business_name=top_rec['business_name'],
                compatibility_score=top_rec['compatibility_score']
            )
            db.session.add(history_entry)
            db.session.commit()
        
        return jsonify({
            "success": True,
            "user_profile": user_profile,
            "recommendations": recommendations
        })
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/business/<int:business_id>', methods=['GET'])
@jwt_required()
def get_business_details(business_id):
    """Get business details (requires authentication)"""
    try:
        result = recommendation_engine.get_business_details(business_id)
        return jsonify(result) if result['success'] else (jsonify(result), 404)
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/fraud-check', methods=['POST'])
@jwt_required()
def fraud_check():
    """Check fraud risk (requires authentication)"""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        result = fraud_detector.detect_fraud(data)
        return jsonify({"success": True, "analysis": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

@jwt.unauthorized_loader
def unauthorized_callback(callback):
    return jsonify({"error": "Missing or invalid authentication token"}), 401

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({"error": "Token has expired"}), 401

# ============================================================================
# Run Application
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 STARTING AI BUSINESS ADVISOR API SERVER (WITH AUTHENTICATION)")
    print("="*70)
    print(f"📍 Server: http://{HOST}:{PORT}")
    print(f"📍 Local: http://localhost:{PORT}")
    print("="*70 + "\n")
    
    app.run(host=HOST, port=PORT, debug=DEBUG)