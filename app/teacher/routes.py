from flask import request, jsonify, session
from app.teacher import teacher_bp
from app.database import get_supabase_client
from app.middleware import login_required, role_required
from datetime import datetime

@teacher_bp.route('/dashboard', methods=['GET'])
@login_required
@role_required('teacher')
def get_dashboard():
    try:
        supabase = get_supabase_client()
        user_id = session['user_id']

        teacher_result = supabase.table('teachers').select('*').eq('user_id', user_id).execute()

        if not teacher_result.data:
            return jsonify({'error': 'Teacher record not found'}), 404

        teacher = teacher_result.data[0]

        classes_result = supabase.table('teacher_class_mapping').select(
            '*, classes(*)'
        ).eq('teacher_id', teacher['id']).execute()

        subjects_result = supabase.table('subjects').select(
            '*, classes(name)'
        ).eq('teacher_id', teacher['id']).execute()

        return jsonify({
            'teacher': teacher,
            'classes': classes_result.data if classes_result.data else [],
            'subjects': subjects_result.data if subjects_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/classes', methods=['GET'])
@login_required
@role_required('teacher')
def get_classes():
    try:
        supabase = get_supabase_client()

        classes_result = supabase.table('classes').select('*').execute()

        return jsonify({
            'classes': classes_result.data if classes_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/class/<class_id>/students', methods=['GET'])
@login_required
@role_required('teacher')
def get_class_students(class_id):
    try:
        supabase = get_supabase_client()

        students_result = supabase.table('students').select('*').eq('class_id', class_id).execute()

        return jsonify({
            'students': students_result.data if students_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/class/<class_id>/attendance', methods=['GET'])
@login_required
@role_required('teacher')
def get_class_attendance(class_id):
    try:
        supabase = get_supabase_client()

        date = request.args.get('date', datetime.now().date().isoformat())

        attendance_result = supabase.table('attendance').select(
            '*, students(name, roll_number), subjects(name, code)'
        ).eq('class_id', class_id).eq('date', date).execute()

        return jsonify({
            'attendance': attendance_result.data if attendance_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/assign-camera', methods=['POST'])
@login_required
@role_required('teacher')
def assign_camera():
    try:
        data = request.get_json()
        class_id = data.get('class_id')
        camera_id = data.get('camera_id')

        if not class_id or not camera_id:
            return jsonify({'error': 'Missing required fields'}), 400

        supabase = get_supabase_client()

        existing = supabase.table('class_camera_mapping').select('*').eq(
            'class_id', class_id
        ).eq('camera_id', camera_id).execute()

        if existing.data:
            return jsonify({'error': 'Camera already assigned to this class'}), 400

        result = supabase.table('class_camera_mapping').insert({
            'class_id': class_id,
            'camera_id': camera_id
        }).execute()

        return jsonify({
            'message': 'Camera assigned successfully',
            'mapping': result.data[0] if result.data else None
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/cameras', methods=['GET'])
@login_required
@role_required('teacher')
def get_cameras():
    try:
        supabase = get_supabase_client()

        cameras_result = supabase.table('cameras').select('*').eq('type', 'classroom').execute()

        return jsonify({
            'cameras': cameras_result.data if cameras_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@teacher_bp.route('/subjects', methods=['POST'])
@login_required
@role_required('teacher')
def create_subject():
    try:
        data = request.get_json()
        name = data.get('name')
        code = data.get('code')
        class_id = data.get('class_id')

        if not name or not code or not class_id:
            return jsonify({'error': 'Missing required fields'}), 400

        supabase = get_supabase_client()
        user_id = session['user_id']

        teacher_result = supabase.table('teachers').select('id').eq('user_id', user_id).execute()

        if not teacher_result.data:
            return jsonify({'error': 'Teacher record not found'}), 404

        teacher_id = teacher_result.data[0]['id']

        result = supabase.table('subjects').insert({
            'name': name,
            'code': code,
            'class_id': class_id,
            'teacher_id': teacher_id
        }).execute()

        return jsonify({
            'message': 'Subject created successfully',
            'subject': result.data[0] if result.data else None
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500
