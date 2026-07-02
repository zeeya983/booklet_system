"""
app.py - Main Flask application
"""

from flask import Flask, jsonify
from flask_cors import CORS
from database import init_db
from routers.records import records_bp
from routers.statistics import stats_bp
import os

# ============================================
# CREATE FLASK APP
# ============================================

app = Flask(__name__)

# Configuration
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(BASE_DIR, "instance", "signin.db")}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JSON_SORT_KEYS'] = False

# Enable CORS for all routes
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Initialize database
init_db(app)

# ============================================
# REGISTER BLUEPRINTS
# ============================================

app.register_blueprint(records_bp)
app.register_blueprint(stats_bp)

# ============================================
# ROOT ENDPOINT
# ============================================

@app.route('/')
def index():
    return jsonify({
        'name': 'Student Sign-In API',
        'version': '1.0.0',
        'endpoints': {
            'records': '/api/records/',
            'latest': '/api/records/latest',
            'statistics': '/api/stats/'
        }
    }), 200

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'database': 'connected'
    }), 200

# ============================================
# ERROR HANDLERS
# ============================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'message': 'Endpoint not found',
        'errors': [str(error)]
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'message': 'Internal server error',
        'errors': [str(error)]
    }), 500

# ============================================
# RUN THE APP
# ============================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 STUDENT SIGN-IN API SERVER")
    print("="*60)
    print(f"📁 Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print("📱 Local: http://localhost:5001")
    print("📱 API Docs:")
    print("   - POST   /api/records/           Create record")
    print("   - GET    /api/records/           Get all records")
    print("   - GET    /api/records/latest     Get latest records")
    print("   - GET    /api/records/{id}       Get record by ID")
    print("   - PUT    /api/records/{id}       Update record")
    print("   - DELETE /api/records/{id}       Delete record")
    print("   - PATCH  /api/records/{id}/submit Update submission")
    print("   - GET    /api/stats/             Get statistics")
    print("="*60 + "\n")
    
    app.run(host='0.0.0.0', port=5001, debug=True)