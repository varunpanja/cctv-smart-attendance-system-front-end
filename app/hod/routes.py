from flask import request, jsonify, session
from app.hod import hod_bp
from app.database import get_supabase_client
from app.middleware import login_required, role_required

@hod_bp.route('/dashboard', methods=['GET'])
@login_required
@role_required('hod')
def get_dashboard():
    try:
        supabase = get_supabase_client()

        teachers_result = supabase.table('teachers').select('*').execute()
        students_result = supabase.table('students').select('*').execute()
        classes_result = supabase.table('classes').select('*').execute()
        cameras_result = supabase.table('cameras').select('*').execute()

        return jsonify({
            'stats': {
                'total_teachers': len(teachers_result.data) if teachers_result.data else 0,
                'total_students': len(students_result.data) if students_result.data else 0,
                'total_classes': len(classes_result.data) if classes_result.data else 0,
                'total_cameras': len(cameras_result.data) if cameras_result.data else 0
            }
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hod_bp.route('/teachers', methods=['GET'])
@login_required
@role_required('hod')
def get_teachers():
    try:
        supabase = get_supabase_client()

        teachers_result = supabase.table('teachers').select('*, users(email)').execute()

        return jsonify({
            'teachers': teachers_result.data if teachers_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hod_bp.route('/cameras', methods=['GET'])
@login_required
@role_required('hod')
def get_cameras():
    try:
        supabase = get_supabase_client()

        cameras_result = supabase.table('cameras').select('*').execute()

        return jsonify({
            'cameras': cameras_result.data if cameras_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hod_bp.route('/cameras', methods=['POST'])
@login_required
@role_required('hod')
def create_camera():
    try:
        data = request.get_json()
        name = data.get('name')
        rtsp_url = data.get('rtsp_url')
        camera_type = data.get('type')
        location = data.get('location')

        if not name or not camera_type or not location:
            return jsonify({'error': 'Missing required fields'}), 400

        if camera_type not in ['classroom', 'corridor']:
            return jsonify({'error': 'Invalid camera type'}), 400

        supabase = get_supabase_client()

        result = supabase.table('cameras').insert({
            'name': name,
            'rtsp_url': rtsp_url,
            'type': camera_type,
            'location': location,
            'is_active': True
        }).execute()

        return jsonify({
            'message': 'Camera created successfully',
            'camera': result.data[0] if result.data else None
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hod_bp.route('/cameras/<camera_id>', methods=['PUT'])
@login_required
@role_required('hod')
def update_camera(camera_id):
    try:
        data = request.get_json()

        supabase = get_supabase_client()

        result = supabase.table('cameras').update(data).eq('id', camera_id).execute()

        return jsonify({
            'message': 'Camera updated successfully',
            'camera': result.data[0] if result.data else None
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hod_bp.route('/assign-camera', methods=['POST'])
@login_required
@role_required('hod')
def assign_camera_to_teacher():
    try:
        data = request.get_json()
        teacher_id = data.get('teacher_id')
        class_id = data.get('class_id')

        if not teacher_id or not class_id:
            return jsonify({'error': 'Missing required fields'}), 400

        supabase = get_supabase_client()

        existing = supabase.table('teacher_class_mapping').select('*').eq(
            'teacher_id', teacher_id
        ).eq('class_id', class_id).execute()

        if existing.data:
            return jsonify({'error': 'Teacher already assigned to this class'}), 400

        result = supabase.table('teacher_class_mapping').insert({
            'teacher_id': teacher_id,
            'class_id': class_id
        }).execute()

        return jsonify({
            'message': 'Teacher assigned to class successfully',
            'mapping': result.data[0] if result.data else None
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hod_bp.route('/student/<student_id>', methods=['GET'])
@login_required
@role_required('hod')
def get_student_details(student_id):
    try:
        supabase = get_supabase_client()

        student_result = supabase.table('students').select(
            '*, classes(name), users(email)'
        ).eq('id', student_id).execute()

        if not student_result.data:
            return jsonify({'error': 'Student not found'}), 404

        student = student_result.data[0]

        attendance_result = supabase.table('attendance').select('*').eq('student_id', student_id).execute()

        total_classes = len(attendance_result.data) if attendance_result.data else 0

        return jsonify({
            'student': student,
            'attendance_count': total_classes,
            'attendance_records': attendance_result.data if attendance_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@hod_bp.route('/search-student', methods=['GET'])
@login_required
@role_required('hod')
def search_student():
    try:
        roll_number = request.args.get('roll_number')

        if not roll_number:
            return jsonify({'error': 'Roll number is required'}), 400

        supabase = get_supabase_client()

        student_result = supabase.table('students').select(
            '*, classes(name), users(email)'
        ).eq('roll_number', roll_number).execute()

        if not student_result.data:
            return jsonify({'error': 'Student not found'}), 404

        return jsonify({
            'student': student_result.data[0]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
