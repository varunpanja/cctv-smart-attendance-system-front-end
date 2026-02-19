# CCTV Smart Attendance System - Setup Guide

## System Overview

A complete CCTV-based automated attendance system using facial recognition with three user roles: Student, Teacher, and HOD.

## Prerequisites

- Node.js 18+ and npm
- Python 3.9+
- Webcam for face capture
- Supabase account

## Installation Steps

### 1. Install Frontend Dependencies

```bash
npm install
```

### 2. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create a `.env` file in the project root:

```env
VITE_SUPABASE_URL=your_supabase_project_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
SUPABASE_URL=your_supabase_project_url
SUPABASE_SERVICE_KEY=your_supabase_service_role_key
FLASK_SECRET_KEY=your_random_secret_key
FLASK_PORT=5000
```

Get your Supabase credentials from: https://app.supabase.com/project/_/settings/api

### 4. Database Setup

The database schema has been automatically created via Supabase migrations. The following tables are available:

- users (authentication)
- students, teachers, hod (role-specific data)
- classes, subjects, schedule (academic structure)
- cameras, class_camera_mapping (camera management)
- face_embeddings (facial recognition data)
- attendance (attendance records)

All tables have Row Level Security (RLS) enabled with appropriate policies.

### 5. Run the Application

**Terminal 1 - Flask Backend:**
```bash
python run.py
```

The Flask API will run on `http://localhost:5000`

**Terminal 2 - React Frontend:**
```bash
npm run dev
```

The React app will run on `http://localhost:5173`

## Testing the System

### 1. Create Test Users

#### Student Account:
1. Navigate to http://localhost:5173/signup
2. Fill in details:
   - Name: Test Student
   - Email: student@test.com
   - Password: password123
   - Role: Student
   - Roll Number: 21CS001
3. **IMPORTANT:** Capture your face using the webcam
4. Complete registration

#### Teacher Account:
1. Navigate to http://localhost:5173/signup
2. Fill in details:
   - Name: Test Teacher
   - Email: teacher@test.com
   - Password: password123
   - Role: Teacher
3. Complete registration

#### HOD Account:
1. Navigate to http://localhost:5173/signup
2. Fill in details:
   - Name: Test HOD
   - Email: hod@test.com
   - Password: password123
   - Role: HOD
3. Complete registration

### 2. Test Webcam Access

Open browser console and run:
```bash
curl http://localhost:5000/api/camera/test-webcam
```

Should return: `{"available": true}`

### 3. Create Test Data (Optional)

You can manually add:
- Classes via Supabase dashboard
- Subjects assigned to teachers
- Camera configurations
- Schedule entries

## Key Features

### Student Module
- Mandatory face capture during signup
- View attendance records
- View today's schedule
- Attendance statistics

### Teacher Module
- Create class groups
- Assign students to classes
- Assign classroom cameras
- Start attendance sessions with live recognition
- View attendance reports

### HOD Module
- View all teachers and students
- Manage cameras (add/edit/assign)
- Search students by roll number
- View corridor surveillance feeds
- Monitor system statistics

## Face Recognition Flow

1. **Signup:** Student face is captured, detected with YOLO, encoded with FaceNet, stored in database
2. **Attendance:** Camera captures frame → Face detection → Embedding generation → Similarity matching → Auto-mark if match > threshold
3. **Duplicate Prevention:** Cache system prevents marking same student twice in same period

## Security Features

- Password hashing with Werkzeug
- Session-based authentication
- Role-based access control
- Row Level Security on all database tables
- Restrictive RLS policies
- Safe database access (no raw SQL injection risk)

## Troubleshooting

### Camera Access Issues
- Ensure browser has camera permissions
- Use HTTPS or localhost (required for getUserMedia API)
- Check if another application is using the camera

### Face Detection Fails
- Ensure good lighting
- Face should be clearly visible and front-facing
- Only one face should be in frame during signup

### Authentication Errors
- Check Supabase credentials in .env
- Verify RLS policies are enabled
- Check browser console for detailed errors

### RTSP Camera Integration (Future)

To add CCTV cameras:
1. Login as HOD
2. Navigate to Camera Management
3. Add camera with RTSP URL: `rtsp://username:password@camera_ip:port/stream`
4. Assign camera to classroom

Current implementation uses webcam for testing. RTSP streaming can be enabled by updating the camera stream endpoint in `app/camera/routes.py`.

## Performance Considerations

- Face embeddings are 512-dimensional vectors stored as JSON
- Cosine similarity matching is fast for small datasets (<1000 students)
- For larger deployments, consider vector databases like pgvector
- Attendance cache prevents duplicate API calls
- YOLO detection can be GPU-accelerated for better performance

## Next Steps

1. Test with real CCTV cameras
2. Add attendance reports and analytics
3. Implement notification system
4. Add schedule management UI
5. Deploy to production environment

## Support

For issues or questions:
1. Check database logs in Supabase dashboard
2. Check Flask console for backend errors
3. Check browser console for frontend errors
4. Verify all environment variables are set correctly
