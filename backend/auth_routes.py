from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import db, User, SearchHistory
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

# ============================================================================
# ROUTE 1: User Registration
# ============================================================================

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    
    Request Body:
    {
        "username": "john_doe",
        "email": "john@example.com",
        "password": "secure_password123"
    }
    """
    try:
        data = request.json
        
        # Validate input
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({"error": "Username, email, and password are required"}), 400
        
        username = data.get('username').strip()
        email = data.get('email').strip().lower()
        password = data.get('password')
        
        # Validate password length
        if len(password) < 6:
            return jsonify({"error": "Password must be at least 6 characters"}), 400
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            return jsonify({"error": "Username already exists"}), 409
        
        if User.query.filter_by(email=email).first():
            return jsonify({"error": "Email already registered"}), 409
        
        # Create new user
        new_user = User(username=username, email=email)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=str(new_user.id))
        
        return jsonify({
            "success": True,
            "message": "User registered successfully",
            "user": new_user.to_dict(),
            "access_token": access_token
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================================================
# ROUTE 2: User Login
# ============================================================================

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login user
    
    Request Body:
    {
        "email": "john@example.com",
        "password": "secure_password123"
    }
    """
    try:
        data = request.json
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({"error": "Email and password are required"}), 400
        
        email = data.get('email').strip().lower()
        password = data.get('password')
        
        # Find user
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            return jsonify({"error": "Invalid email or password"}), 401
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=str(user.id))  # ✅ CORRECT
        
        return jsonify({
            "success": True,
            "message": "Login successful",
            "user": user.to_dict(),
            "access_token": access_token
        })
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================================================
# ROUTE 3: Get Current User Profile
# ============================================================================

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get current user's profile (requires authentication)"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        return jsonify({
            "success": True,
            "user": user.to_dict()
        })
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================================================
# ROUTE 4: Update User Profile
# ============================================================================

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    """
    Update user profile
    
    Request Body:
    {
        "investment_capacity": 2000000,
        "risk_tolerance": 1,
        "experience_years": 3,
        "skills_count": 3
    }
    """
    try:
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({"error": "User not found"}), 404
        
        data = request.json
        
        # Update fields if provided
        if 'investment_capacity' in data:
            user.investment_capacity = float(data['investment_capacity'])
        if 'risk_tolerance' in data:
            user.risk_tolerance = int(data['risk_tolerance'])
        if 'experience_years' in data:
            user.experience_years = int(data['experience_years'])
        if 'skills_count' in data:
            user.skills_count = int(data['skills_count'])
        
        db.session.commit()
        
        return jsonify({
            "success": True,
            "message": "Profile updated successfully",
            "user": user.to_dict()
        })
    
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500

# ============================================================================
# ROUTE 5: Get User's Search History
# ============================================================================

@auth_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    """Get user's search history"""
    try:
        current_user_id = get_jwt_identity()
        
        history = SearchHistory.query.filter_by(user_id=current_user_id)\
                                     .order_by(SearchHistory.searched_at.desc())\
                                     .limit(20)\
                                     .all()
        
        return jsonify({
            "success": True,
            "history": [h.to_dict() for h in history]
        })
    
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500