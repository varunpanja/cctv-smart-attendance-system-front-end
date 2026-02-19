from flask import request, jsonify, Response
from app.camera import camera_bp
from app.database import get_supabase_client
from app.middleware import login_required, role_required
from app.face_recognition import FaceDetector, FaceEncoder, FaceMatcher
import cv2
import numpy as np
import json
from datetime import datetime, date
import base64

detector = FaceDetector()
encoder = FaceEncoder()
matcher = FaceMatcher()

attendance_cache = {}

@camera_bp.route('/capture-face', methods=['POST'])
def capture_face():
    try:
        data = request.get_json()
        image_data = data.get('image')

        if not image_data:
            return jsonify({'error': 'No image provided'}), 400

        img_data = base64.b64decode(image_data.split(',')[1] if ',' in image_data else image_data)
        nparr = np.frombuffer(img_data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        faces = detector.detect_faces(image)

        if not faces or len(faces) == 0:
            return jsonify({'error': 'No face detected. Please ensure your face is clearly visible.'}), 400

        if len(faces) > 1:
            return jsonify({'error': 'Multiple faces detected. Please ensure only one face is in frame.'}), 400

        face = faces[0]
        face_crop = detector.crop_face(image, face['bbox'])

        if face_crop is None:
            return jsonify({'error': 'Failed to crop face'}), 400

        embedding = encoder.encode_face(face_crop)

        if embedding is None:
            return jsonify({'error': 'Failed to generate face embedding'}), 400

        return jsonify({
            'success': True,
            'embedding': json.dumps(embedding),
            'confidence': face['confidence']
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@camera_bp.route('/recognize-face', methods=['POST'])
@login_required
@role_required('teacher', 'hod')
def recognize_face():
    try:
        data = request.get_json()
        image_data = data.get('image')
        class_id = data.get('class_id')
        subject_id = data.get('subject_id')
        period_number = data.get('period_number')
        camera_id = data.get('camera_id')

        if not image_data or not class_id or not subject_id or not period_number:
            return jsonify({'error': 'Missing required fields'}), 400

        img_data = base64.b64decode(image_data.split(',')[1] if ',' in image_data else image_data)
        nparr = np.frombuffer(img_data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        faces = detector.detect_faces(image)

        if not faces or len(faces) == 0:
            return jsonify({'error': 'No face detected'}), 400

        supabase = get_supabase_client()

        students_result = supabase.table('students').select('id, roll_number, name').eq('class_id', class_id).execute()

        if not students_result.data:
            return jsonify({'error': 'No students found in this class'}), 404

        student_ids = [s['id'] for s in students_result.data]

        embeddings_result = supabase.table('face_embeddings').select('*').in_('student_id', student_ids).execute()

        if not embeddings_result.data:
            return jsonify({'error': 'No face embeddings found for students in this class'}), 404

        recognized_students = []

        for face in faces:
            face_crop = detector.crop_face(image, face['bbox'])

            if face_crop is None:
                continue

            query_embedding = encoder.encode_face(face_crop)

            if query_embedding is None:
                continue

            match_result = matcher.match_face(query_embedding, embeddings_result.data)

            if match_result['matched']:
                student_id = match_result['student_id']
                confidence = match_result['confidence']

                cache_key = f"{student_id}_{date.today().isoformat()}_{period_number}"

                if cache_key in attendance_cache:
                    continue

                existing_attendance = supabase.table('attendance').select('id').eq(
                    'student_id', student_id
                ).eq('date', date.today().isoformat()).eq('period_number', period_number).execute()

                if not existing_attendance.data:
                    attendance_result = supabase.table('attendance').insert({
                        'student_id': student_id,
                        'class_id': class_id,
                        'subject_id': subject_id,
                        'camera_id': camera_id,
                        'date': date.today().isoformat(),
                        'period_number': period_number,
                        'confidence_score': confidence,
                        'timestamp': datetime.now().isoformat()
                    }).execute()

                    if attendance_result.data:
                        attendance_cache[cache_key] = True

                        student_info = next((s for s in students_result.data if s['id'] == student_id), None)

                        recognized_students.append({
                            'student_id': student_id,
                            'name': student_info['name'] if student_info else 'Unknown',
                            'roll_number': student_info['roll_number'] if student_info else 'Unknown',
                            'confidence': confidence,
                            'attendance_marked': True
                        })

        return jsonify({
            'recognized': recognized_students,
            'total_faces': len(faces)
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@camera_bp.route('/stream/<camera_id>')
@login_required
@role_required('teacher', 'hod')
def camera_stream(camera_id):
    def generate():
        cap = cv2.VideoCapture(0)

        while True:
            success, frame = cap.read()

            if not success:
                break

            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

        cap.release()

    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

@camera_bp.route('/test-webcam', methods=['GET'])
def test_webcam():
    try:
        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            return jsonify({'available': False, 'error': 'Cannot access webcam'}), 200

        ret, frame = cap.read()
        cap.release()

        if ret:
            return jsonify({'available': True}), 200
        else:
            return jsonify({'available': False, 'error': 'Cannot read from webcam'}), 200

    except Exception as e:
        return jsonify({'available': False, 'error': str(e)}), 200
