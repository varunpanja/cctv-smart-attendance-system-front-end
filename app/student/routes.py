from flask import request, jsonify, session
from app.student import student_bp
from app.database import get_supabase_client
from app.middleware import login_required, role_required
from datetime import datetime, timedelta

@student_bp.route('/dashboard', methods=['GET'])
@login_required
@role_required('student')
def get_dashboard():
    try:
        supabase = get_supabase_client()
        user_id = session['user_id']

        student_result = supabase.table('students').select('*, classes(*)').eq('user_id', user_id).execute()

        if not student_result.data:
            return jsonify({'error': 'Student record not found'}), 404

        student = student_result.data[0]

        attendance_result = supabase.table('attendance').select('*').eq('student_id', student['id']).execute()

        total_classes = len(attendance_result.data) if attendance_result.data else 0

        today = datetime.now().date()
        month_start = today.replace(day=1)

        attendance_this_month = supabase.table('attendance').select('*').eq(
            'student_id', student['id']
        ).gte('date', month_start.isoformat()).execute()

        classes_this_month = len(attendance_this_month.data) if attendance_this_month.data else 0

        schedule_result = supabase.table('schedule').select('*, subjects(name, code)').eq(
            'class_id', student['class_id']
        ).eq('day_of_week', datetime.now().weekday()).execute()

        return jsonify({
            'student': student,
            'stats': {
                'total_classes': total_classes,
                'classes_this_month': classes_this_month
            },
            'today_schedule': schedule_result.data if schedule_result.data else []
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@student_bp.route('/attendance', methods=['GET'])
@login_required
@role_required('student')
def get_attendance():
    try:
        supabase = get_supabase_client()
        user_id = session['user_id']

        student_result = supabase.table('students').select('id').eq('user_id', user_id).execute()

        if not student_result.data:
            return jsonify({'error': 'Student record not found'}), 404

        student_id = student_result.data[0]['id']

        attendance_result = supabase.table('attendance').select(
            '*, subjects(name, code), classes(name)'
        ).eq('student_id', student_id).order('date', desc=True).execute()

        attendance_by_month = {}
        if attendance_result.data:
            for record in attendance_result.data:
                month_key = record['date'][:7]
                if month_key not in attendance_by_month:
                    attendance_by_month[month_key] = []
                attendance_by_month[month_key].append(record)

        return jsonify({
            'attendance': attendance_result.data if attendance_result.data else [],
            'by_month': attendance_by_month
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@student_bp.route('/attendance/stats', methods=['GET'])
@login_required
@role_required('student')
def get_attendance_stats():
    try:
        supabase = get_supabase_client()
        user_id = session['user_id']

        student_result = supabase.table('students').select('id, class_id').eq('user_id', user_id).execute()

        if not student_result.data:
            return jsonify({'error': 'Student record not found'}), 404

        student_id = student_result.data[0]['id']
        class_id = student_result.data[0]['class_id']

        attendance_result = supabase.table('attendance').select('*').eq('student_id', student_id).execute()

        total_attended = len(attendance_result.data) if attendance_result.data else 0

        subjects_result = supabase.table('subjects').select('id, name, code').eq('class_id', class_id).execute()

        subject_stats = []
        for subject in subjects_result.data if subjects_result.data else []:
            subject_attendance = supabase.table('attendance').select('*').eq(
                'student_id', student_id
            ).eq('subject_id', subject['id']).execute()

            attended = len(subject_attendance.data) if subject_attendance.data else 0

            schedule_count = supabase.table('schedule').select('*').eq(
                'class_id', class_id
            ).eq('subject_id', subject['id']).execute()

            total_classes = len(schedule_count.data) * 4 if schedule_count.data else attended

            percentage = (attended / total_classes * 100) if total_classes > 0 else 0

            subject_stats.append({
                'subject': subject,
                'attended': attended,
                'total': total_classes,
                'percentage': round(percentage, 2)
            })

        return jsonify({
            'total_attended': total_attended,
            'subject_stats': subject_stats
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
