"""
database.py - Database connection and initialization
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime

db = SQLAlchemy()

def init_db(app):
    """Initialize database with Flask app"""
    db.init_app(app)
    Migrate(app, db)
    
    with app.app_context():
        db.create_all()
        print("✅ Database tables created successfully")

def get_db():
    """Get database session"""
    return db.session