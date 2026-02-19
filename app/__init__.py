from flask import Flask
from flask_cors import CORS
import os
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-change-in-production')

    CORS(app, supports_credentials=True, origins=['http://localhost:5173'])

    from app.auth import auth_bp
    from app.student import student_bp
    from app.teacher import teacher_bp
    from app.hod import hod_bp
    from app.camera import camera_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(teacher_bp, url_prefix='/api/teacher')
    app.register_blueprint(hod_bp, url_prefix='/api/hod')
    app.register_blueprint(camera_bp, url_prefix='/api/camera')

    return app
