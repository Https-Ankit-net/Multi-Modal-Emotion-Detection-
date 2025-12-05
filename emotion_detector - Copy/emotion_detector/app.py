from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime
from flask_cors import CORS
import cv2
import numpy as np
import base64
import os
import sys
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

# Add the detection_models directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'detection_models'))

from detection_models.face_emotion import analyze_face_emotion
from detection_models.speech_emotion import load_speech_model, predict_emotion_from_audio

# Initialize Flask app
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_AUDIO_EXTENSIONS = {'wav', 'mp3', 'ogg', 'm4a'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['SECRET_KEY'] = 'dev-secret-key' # Change in production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///emotion_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    age = db.Column(db.Integer)
    profession = db.Column(db.String(100))
    photo_filename = db.Column(db.String(100))
    predictions = db.relationship('Prediction', backref='user', lazy=True)

class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    emotion = db.Column(db.String(50), nullable=False)
    prediction_type = db.Column(db.String(20), nullable=False) # 'face' or 'audio'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create upload folder if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Load the speech emotion detection model at startup
model_dir = os.path.join(os.path.dirname(__file__), 'detection_models')
success, message = load_speech_model(model_dir)
print(f"[Speech Model] {message}")

def allowed_audio_file(filename):
    """Check if the uploaded file has an allowed audio extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_AUDIO_EXTENSIONS

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def index():
    """Serve the main HTML page."""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Login Unsuccessful. Please check email and password')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        user = User.query.filter_by(email=email).first()
        
        if user:
            flash('Email already exists')
            return redirect(url_for('register'))
            
        # Handle photo upload
        if 'photo' not in request.files:
            flash('No photo uploaded')
            return redirect(url_for('register'))
            
        file = request.files['photo']
        if file.filename == '':
            flash('No photo selected')
            return redirect(url_for('register'))
            
        filename = secure_filename(file.filename)
        # Save photo with unique name to avoid collisions
        unique_filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
        
        new_user = User(
            email=email,
            password=generate_password_hash(request.form.get('password')),
            name=request.form.get('name'),
            phone=request.form.get('phone'),
            age=request.form.get('age'),
            profession=request.form.get('profession'),
            photo_filename=unique_filename
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        return redirect(url_for('index'))
        
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    predictions = Prediction.query.filter_by(user_id=current_user.id).order_by(Prediction.date.desc()).all()
    return render_template('dashboard.html', predictions=predictions)

@app.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        current_user.phone = request.form.get('phone')
        current_user.age = request.form.get('age')
        current_user.profession = request.form.get('profession')
        
        if 'photo' in request.files:
            file = request.files['photo']
            if file.filename != '':
                # Delete old photo if it exists
                if current_user.photo_filename:
                    old_path = os.path.join(app.config['UPLOAD_FOLDER'], current_user.photo_filename)
                    if os.path.exists(old_path):
                        os.remove(old_path)
                        
                filename = secure_filename(file.filename)
                unique_filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
                current_user.photo_filename = unique_filename
        
        db.session.commit()
        flash('Profile updated successfully')
        return redirect(url_for('dashboard'))
        
    return render_template('edit_profile.html')

@app.route('/api/analyze-face', methods=['POST'])
def analyze_face():
    """
    Analyzes a single frame from the webcam for emotion detection.
    Expects a JSON payload with a base64-encoded image.
    """
    try:
        data = request.get_json()
        if not data or 'image' not in data:
            return jsonify({'error': 'No image provided'}), 400
        
        # Decode the base64 image
        image_data = data['image'].split(',')[1]  # Remove the data:image/jpeg;base64, prefix
        image_bytes = base64.b64decode(image_data)
        image_np = np.frombuffer(image_bytes, dtype=np.uint8)
        image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)
        
        if image is None:
            return jsonify({'error': 'Failed to decode image'}), 400
        
        # Analyze the emotion
        emotion = analyze_face_emotion(image)
        
        # Save prediction if user is logged in
        if current_user.is_authenticated:
            prediction = Prediction(
                user_id=current_user.id,
                emotion=emotion,
                prediction_type='face'
            )
            db.session.add(prediction)
            db.session.commit()
        
        return jsonify({'emotion': emotion}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze-speech', methods=['POST'])
def analyze_speech():
    """
    Analyzes an uploaded audio file for emotion detection.
    Expects a multipart form with an 'audio' file.
    """
    try:
        # Check if a file was uploaded
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file provided'}), 400
        
        file = request.files['audio']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_audio_file(file.filename):
            return jsonify({'error': 'Invalid file format. Allowed: wav, mp3, ogg, m4a'}), 400
        
        # Save the uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Predict emotion from the audio file
        emotion, error = predict_emotion_from_audio(filepath)
        
        # Clean up the uploaded file
        try:
            os.remove(filepath)
        except:
            pass
        
        if error:
            return jsonify({'error': error}), 500
            
        # Save prediction if user is logged in
        if current_user.is_authenticated:
            prediction = Prediction(
                user_id=current_user.id,
                emotion=emotion,
                prediction_type='audio'
            )
            db.session.add(prediction)
            db.session.commit()
        
        return jsonify({'emotion': emotion}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({'status': 'ok', 'message': 'Emotion Detection API is running'}), 200

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("[Flask] Starting Emotion Detection Web Application...")
    print("[Flask] Listening on http://localhost:5000")
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)

