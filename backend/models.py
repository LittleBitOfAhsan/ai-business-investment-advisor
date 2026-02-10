from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from datetime import datetime

db = SQLAlchemy()
bcrypt = Bcrypt()

class User(db.Model):
    """User model for authentication"""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    
    # User profile
    investment_capacity = db.Column(db.Float, default=0)
    risk_tolerance = db.Column(db.Integer, default=1)  # 0=Low, 1=Med, 2=High
    experience_years = db.Column(db.Integer, default=0)
    skills_count = db.Column(db.Integer, default=2)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    search_history = db.relationship('SearchHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if password matches"""
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'investment_capacity': self.investment_capacity,
            'risk_tolerance': self.risk_tolerance,
            'experience_years': self.experience_years,
            'skills_count': self.skills_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

class SearchHistory(db.Model):
    """Store user's search history and recommendations"""
    
    __tablename__ = 'search_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Search parameters
    investment = db.Column(db.Float)
    risk_tolerance = db.Column(db.Integer)
    experience = db.Column(db.Integer)
    
    # Top recommendation received
    recommended_business_name = db.Column(db.String(200))
    compatibility_score = db.Column(db.Float)
    
    # Timestamp
    searched_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'investment': self.investment,
            'risk_tolerance': self.risk_tolerance,
            'experience': self.experience,
            'recommended_business': self.recommended_business_name,
            'compatibility': self.compatibility_score,
            'searched_at': self.searched_at.isoformat() if self.searched_at else None
        }