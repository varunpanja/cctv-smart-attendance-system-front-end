from flask import Blueprint

hod_bp = Blueprint('hod', __name__)

from app.hod import routes
