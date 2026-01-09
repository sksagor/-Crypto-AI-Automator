# simple_app.py
from flask import Flask, jsonify
import logging
from pathlib import Path

# Setup logging
project_root = Path(__file__).parent
log_dir = project_root / 'logs'
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_dir / 'app.log'),
        logging.StreamHandler()
    ]
)

app = Flask(__name__)

# Basic configuration
app.config['SECRET_KEY'] = 'dev-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy(app)

# Simple model
class TestPost(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200))

# Routes
@app.route('/')
def index():
    return jsonify({'message': 'Crypto AI Automator', 'status': 'running'})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

@app.route('/test')
def test():
    return jsonify({'test': 'success'})

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(e):
    logging.error(f"Internal error: {e}")
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("=" * 50)
        print("🚀 Crypto AI Automator - Minimal Version")
        print("=" * 50)
        print("🔗 http://localhost:5000")
        print("📡 http://localhost:5000/health")
        print("🧪 http://localhost:5000/test")
        print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)