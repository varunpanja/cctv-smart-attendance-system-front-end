from flask import Blueprint

camera_bp = Blueprint('camera', __name__)

from app.camera import routes
