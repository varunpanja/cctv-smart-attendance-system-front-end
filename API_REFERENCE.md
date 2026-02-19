# API Reference

## Base URL
```
http://localhost:5000/api
```

## Authentication Endpoints

### POST /auth/signup
Register a new user (Student/Teacher/HOD)

**Request Body:**
```json
{
  "email": "string",
  "password": "string",
  "role": "student|teacher|hod",
  "name": "string",
  "roll_number": "string (required for students)",
  "class_id": "string (optional for students)",
  "face_embedding": "string (required for students)"
}
```

**Response:** `201 Created`
```json
{
  "message": "Registration successful",
  "user_id": "uuid",
  "role": "student"
}
```

### POST /auth/login
Login to the system

**Request Body:**
```json
{
  "email": "string",
  "password": "string"
}
```

**Response:** `200 OK`
```json
{
  "message": "Login successful",
  "user": {
    "id": "uuid",
    "email": "string",
    "role": "string"
  },
  "role_data": {}
}
```

### POST /auth/logout
Logout from the system

**Response:** `200 OK`
```json
{
  "message": "Logout successful"
}
```

### GET /auth/check
Check authentication status

**Response:** `200 OK`
```json
{
  "authenticated": true,
  "user": {
    "id": "uuid",
    "email": "string",
    "role": "string"
  }
}
```

## Student Endpoints

### GET /student/dashboard
Get student dashboard data (requires authentication, student role)

**Response:** `200 OK`
```json
{
  "student": {
    "id": "uuid",
    "name": "string",
    "roll_number": "string",
    "classes": {}
  },
  "stats": {
    "total_classes": 0,
    "classes_this_month": 0
  },
  "today_schedule": []
}
```

### GET /student/attendance
Get student attendance records

**Response:** `200 OK`
```json
{
  "attendance": [],
  "by_month": {}
}
```

### GET /student/attendance/stats
Get attendance statistics by subject

**Response:** `200 OK`
```json
{
  "total_attended": 0,
  "subject_stats": []
}
```

## Teacher Endpoints

### GET /teacher/dashboard
Get teacher dashboard data (requires authentication, teacher role)

**Response:** `200 OK`
```json
{
  "teacher": {},
  "classes": [],
  "subjects": []
}
```

### GET /teacher/classes
Get all classes

**Response:** `200 OK`
```json
{
  "classes": []
}
```

### GET /teacher/class/{class_id}/students
Get students in a class

**Response:** `200 OK`
```json
{
  "students": []
}
```

### GET /teacher/class/{class_id}/attendance
Get attendance for a class

**Query Parameters:**
- `date` (optional): Date in ISO format (YYYY-MM-DD)

**Response:** `200 OK`
```json
{
  "attendance": []
}
```

### POST /teacher/assign-camera
Assign camera to class

**Request Body:**
```json
{
  "class_id": "uuid",
  "camera_id": "uuid"
}
```

**Response:** `201 Created`
```json
{
  "message": "Camera assigned successfully",
  "mapping": {}
}
```

### GET /teacher/cameras
Get all classroom cameras

**Response:** `200 OK`
```json
{
  "cameras": []
}
```

### POST /teacher/subjects
Create a new subject

**Request Body:**
```json
{
  "name": "string",
  "code": "string",
  "class_id": "uuid"
}
```

**Response:** `201 Created`
```json
{
  "message": "Subject created successfully",
  "subject": {}
}
```

## HOD Endpoints

### GET /hod/dashboard
Get HOD dashboard data (requires authentication, hod role)

**Response:** `200 OK`
```json
{
  "stats": {
    "total_teachers": 0,
    "total_students": 0,
    "total_classes": 0,
    "total_cameras": 0
  }
}
```

### GET /hod/teachers
Get all teachers

**Response:** `200 OK`
```json
{
  "teachers": []
}
```

### GET /hod/cameras
Get all cameras

**Response:** `200 OK`
```json
{
  "cameras": []
}
```

### POST /hod/cameras
Create a new camera

**Request Body:**
```json
{
  "name": "string",
  "rtsp_url": "string (optional)",
  "type": "classroom|corridor",
  "location": "string"
}
```

**Response:** `201 Created`
```json
{
  "message": "Camera created successfully",
  "camera": {}
}
```

### PUT /hod/cameras/{camera_id}
Update camera details

**Request Body:**
```json
{
  "name": "string (optional)",
  "rtsp_url": "string (optional)",
  "type": "string (optional)",
  "location": "string (optional)",
  "is_active": "boolean (optional)"
}
```

**Response:** `200 OK`
```json
{
  "message": "Camera updated successfully",
  "camera": {}
}
```

### POST /hod/assign-camera
Assign teacher to class

**Request Body:**
```json
{
  "teacher_id": "uuid",
  "class_id": "uuid"
}
```

**Response:** `201 Created`
```json
{
  "message": "Teacher assigned to class successfully",
  "mapping": {}
}
```

### GET /hod/student/{student_id}
Get student details

**Response:** `200 OK`
```json
{
  "student": {},
  "attendance_count": 0,
  "attendance_records": []
}
```

### GET /hod/search-student
Search student by roll number

**Query Parameters:**
- `roll_number` (required): Student roll number

**Response:** `200 OK`
```json
{
  "student": {}
}
```

## Camera Endpoints

### POST /camera/capture-face
Capture and process face from image

**Request Body:**
```json
{
  "image": "base64 encoded image"
}
```

**Response:** `200 OK`
```json
{
  "success": true,
  "embedding": "json string of embedding array",
  "confidence": 0.95
}
```

**Error Response:** `400 Bad Request`
```json
{
  "error": "No face detected. Please ensure your face is clearly visible."
}
```

### POST /camera/recognize-face
Recognize face and mark attendance (requires authentication, teacher/hod role)

**Request Body:**
```json
{
  "image": "base64 encoded image",
  "class_id": "uuid",
  "subject_id": "uuid",
  "period_number": 1,
  "camera_id": "uuid (optional)"
}
```

**Response:** `200 OK`
```json
{
  "recognized": [
    {
      "student_id": "uuid",
      "name": "string",
      "roll_number": "string",
      "confidence": 0.85,
      "attendance_marked": true
    }
  ],
  "total_faces": 1
}
```

### GET /camera/stream/{camera_id}
Get live camera stream (requires authentication, teacher/hod role)

**Response:** `multipart/x-mixed-replace` (MJPEG stream)

### GET /camera/test-webcam
Test webcam availability

**Response:** `200 OK`
```json
{
  "available": true
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "error": "Error message describing what went wrong"
}
```

### 401 Unauthorized
```json
{
  "error": "Authentication required"
}
```

### 403 Forbidden
```json
{
  "error": "Unauthorized access"
}
```

### 404 Not Found
```json
{
  "error": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "error": "Detailed error message"
}
```

## Authentication

All protected endpoints require session-based authentication. The session cookie is set automatically upon successful login and cleared upon logout.

To access protected endpoints:
1. Login using `/auth/login`
2. Browser automatically sends session cookie with subsequent requests
3. Backend validates session and user role

## Rate Limiting

Currently, no rate limiting is implemented. For production deployment, consider adding rate limiting middleware.

## CORS

CORS is enabled for `http://localhost:5173` (React dev server). Update CORS settings in `app/__init__.py` for production deployment.
