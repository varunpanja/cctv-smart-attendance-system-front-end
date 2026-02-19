from flask import request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from app.auth import auth_bp
from app.database import get_supabase_client
import re

def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

@auth_bp.route('/signup', methods=['POST'])
def signup():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')
        role = data.get('role')
        name = data.get('name')
        roll_number = data.get('roll_number')
        class_id = data.get('class_id')
        face_embedding = data.get('face_embedding')

        if not email or not password or not role or not name:
            return jsonify({'error': 'Missing required fields'}), 400

        if not is_valid_email(email):
            return jsonify({'error': 'Invalid email format'}), 400

        if role not in ['student', 'teacher', 'hod']:
            return jsonify({'error': 'Invalid role'}), 400

        if role == 'student':
            if not roll_number:
                return jsonify({'error': 'Roll number is required for students'}), 400
            if not face_embedding:
                return jsonify({'error': 'Face capture is mandatory for student registration'}), 400

        supabase = get_supabase_client()

        existing_user = supabase.table('users').select('id').eq('email', email).execute()
        if existing_user.data:
            return jsonify({'error': 'Email already registered'}), 400

        password_hash = generate_password_hash(password)

        user_result = supabase.table('users').insert({
            'email': email,
            'password_hash': password_hash,
            'role': role
        }).execute()

        if not user_result.data:
            return jsonify({'error': 'Failed to create user'}), 500

        user_id = user_result.data[0]['id']

        if role == 'student':
            if roll_number:
                existing_roll = supabase.table('students').select('id').eq('roll_number', roll_number).execute()
                if existing_roll.data:
                    supabase.table('users').delete().eq('id', user_id).execute()
                    return jsonify({'error': 'Roll number already exists'}), 400

            student_result = supabase.table('students').insert({
                'user_id': user_id,
                'roll_number': roll_number,
                'name': name,
                'class_id': class_id
            }).execute()

            if not student_result.data:
                supabase.table('users').delete().eq('id', user_id).execute()
                return jsonify({'error': 'Failed to create student record'}), 500

            student_id = student_result.data[0]['id']

            embedding_result = supabase.table('face_embeddings').insert({
                'student_id': student_id,
                'embedding_vector': face_embedding
            }).execute()

            if not embedding_result.data:
                supabase.table('students').delete().eq('id', student_id).execute()
                supabase.table('users').delete().eq('id', user_id).execute()
                return jsonify({'error': 'Failed to store face embedding'}), 500

        elif role == 'teacher':
            teacher_result = supabase.table('teachers').insert({
                'user_id': user_id,
                'name': name
            }).execute()

            if not teacher_result.data:
                supabase.table('users').delete().eq('id', user_id).execute()
                return jsonify({'error': 'Failed to create teacher record'}), 500

        elif role == 'hod':
            hod_result = supabase.table('hod').insert({
                'user_id': user_id,
                'name': name
            }).execute()

            if not hod_result.data:
                supabase.table('users').delete().eq('id', user_id).execute()
                return jsonify({'error': 'Failed to create HOD record'}), 500

        return jsonify({
            'message': 'Registration successful',
            'user_id': user_id,
            'role': role
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400

        supabase = get_supabase_client()

        user_result = supabase.table('users').select('*').eq('email', email).execute()

        if not user_result.data:
            return jsonify({'error': 'Invalid email or password'}), 401

        user = user_result.data[0]

        if not check_password_hash(user['password_hash'], password):
            return jsonify({'error': 'Invalid email or password'}), 401

        session['user_id'] = user['id']
        session['role'] = user['role']
        session['email'] = user['email']

        role_data = None
        if user['role'] == 'student':
            student_result = supabase.table('students').select('*').eq('user_id', user['id']).execute()
            if student_result.data:
                role_data = student_result.data[0]
        elif user['role'] == 'teacher':
            teacher_result = supabase.table('teachers').select('*').eq('user_id', user['id']).execute()
            if teacher_result.data:
                role_data = teacher_result.data[0]
        elif user['role'] == 'hod':
            hod_result = supabase.table('hod').select('*').eq('user_id', user['id']).execute()
            if hod_result.data:
                role_data = hod_result.data[0]

        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user['id'],
                'email': user['email'],
                'role': user['role']
            },
            'role_data': role_data
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logout successful'}), 200

@auth_bp.route('/check', methods=['GET'])
def check_auth():
    if 'user_id' in session:
        return jsonify({
            'authenticated': True,
            'user': {
                'id': session['user_id'],
                'email': session.get('email'),
                'role': session.get('role')
            }
        }), 200
    return jsonify({'authenticated': False}), 200
