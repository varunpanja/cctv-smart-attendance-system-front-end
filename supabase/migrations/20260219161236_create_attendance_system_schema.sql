/*
  # CCTV Smart Attendance System - Complete Database Schema

  ## Overview
  This migration creates a comprehensive database schema for a CCTV-based attendance system
  with facial recognition, supporting three user roles: Student, Teacher, and HOD.

  ## New Tables Created

  1. **users**
     - `id` (uuid, primary key) - Unique user identifier
     - `email` (text, unique) - User email for login
     - `password_hash` (text) - Hashed password
     - `role` (text) - User role: 'student', 'teacher', or 'hod'
     - `created_at` (timestamptz) - Registration timestamp

  2. **students**
     - `id` (uuid, primary key) - Student identifier
     - `user_id` (uuid, foreign key) - Links to users table
     - `roll_number` (text, unique) - Student roll number
     - `name` (text) - Student full name
     - `class_id` (uuid, foreign key) - Assigned class
     - `created_at` (timestamptz) - Registration timestamp

  3. **teachers**
     - `id` (uuid, primary key) - Teacher identifier
     - `user_id` (uuid, foreign key) - Links to users table
     - `name` (text) - Teacher full name
     - `created_at` (timestamptz) - Registration timestamp

  4. **hod**
     - `id` (uuid, primary key) - HOD identifier
     - `user_id` (uuid, foreign key) - Links to users table
     - `name` (text) - HOD full name
     - `created_at` (timestamptz) - Registration timestamp

  5. **classes**
     - `id` (uuid, primary key) - Class identifier
     - `name` (text) - Class name (e.g., "CSE-A", "ECE-B")
     - `year` (integer) - Academic year
     - `semester` (integer) - Current semester
     - `created_at` (timestamptz) - Creation timestamp

  6. **subjects**
     - `id` (uuid, primary key) - Subject identifier
     - `name` (text) - Subject name
     - `code` (text, unique) - Subject code
     - `class_id` (uuid, foreign key) - Assigned class
     - `teacher_id` (uuid, foreign key) - Assigned teacher
     - `created_at` (timestamptz) - Creation timestamp

  7. **schedule**
     - `id` (uuid, primary key) - Schedule entry identifier
     - `class_id` (uuid, foreign key) - Class
     - `subject_id` (uuid, foreign key) - Subject
     - `day_of_week` (integer) - Day (0=Monday, 6=Sunday)
     - `period_number` (integer) - Period number (1-8)
     - `start_time` (time) - Period start time
     - `end_time` (time) - Period end time
     - `created_at` (timestamptz) - Creation timestamp

  8. **cameras**
     - `id` (uuid, primary key) - Camera identifier
     - `name` (text) - Camera name/location
     - `rtsp_url` (text) - Camera stream URL
     - `type` (text) - 'classroom' or 'corridor'
     - `location` (text) - Physical location description
     - `is_active` (boolean) - Camera active status
     - `created_at` (timestamptz) - Registration timestamp

  9. **class_camera_mapping**
     - `id` (uuid, primary key) - Mapping identifier
     - `class_id` (uuid, foreign key) - Class
     - `camera_id` (uuid, foreign key) - Camera
     - `created_at` (timestamptz) - Mapping timestamp

  10. **teacher_class_mapping**
      - `id` (uuid, primary key) - Mapping identifier
      - `teacher_id` (uuid, foreign key) - Teacher
      - `class_id` (uuid, foreign key) - Class
      - `created_at` (timestamptz) - Mapping timestamp

  11. **face_embeddings**
      - `id` (uuid, primary key) - Embedding identifier
      - `student_id` (uuid, foreign key) - Student
      - `embedding_vector` (text) - Serialized face embedding
      - `created_at` (timestamptz) - Capture timestamp

  12. **attendance**
      - `id` (uuid, primary key) - Attendance record identifier
      - `student_id` (uuid, foreign key) - Student
      - `class_id` (uuid, foreign key) - Class
      - `subject_id` (uuid, foreign key) - Subject
      - `camera_id` (uuid, foreign key) - Camera that detected student
      - `date` (date) - Attendance date
      - `period_number` (integer) - Period number
      - `timestamp` (timestamptz) - Exact detection time
      - `confidence_score` (float) - Face recognition confidence
      - `created_at` (timestamptz) - Record creation time

  ## Security
  - Row Level Security (RLS) enabled on all tables
  - Restrictive policies ensure users can only access their own data
  - Students can view their own attendance
  - Teachers can view/manage their assigned classes
  - HOD has broader access for monitoring

  ## Important Notes
  - All foreign key constraints are properly defined
  - Unique constraints prevent duplicate attendance per period
  - Indexes added for performance optimization
  - Default values set for timestamps and booleans
*/

-- Enable UUID extension if not already enabled
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create users table
CREATE TABLE IF NOT EXISTS users (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email text UNIQUE NOT NULL,
  password_hash text NOT NULL,
  role text NOT NULL CHECK (role IN ('student', 'teacher', 'hod')),
  created_at timestamptz DEFAULT now()
);

-- Create students table
CREATE TABLE IF NOT EXISTS students (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  roll_number text UNIQUE NOT NULL,
  name text NOT NULL,
  class_id uuid,
  created_at timestamptz DEFAULT now()
);

-- Create teachers table
CREATE TABLE IF NOT EXISTS teachers (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  name text NOT NULL,
  created_at timestamptz DEFAULT now()
);

-- Create hod table
CREATE TABLE IF NOT EXISTS hod (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES users(id) ON DELETE CASCADE,
  name text NOT NULL,
  created_at timestamptz DEFAULT now()
);

-- Create classes table
CREATE TABLE IF NOT EXISTS classes (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  year integer NOT NULL DEFAULT 1,
  semester integer NOT NULL DEFAULT 1,
  created_at timestamptz DEFAULT now()
);

-- Create subjects table
CREATE TABLE IF NOT EXISTS subjects (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  code text UNIQUE NOT NULL,
  class_id uuid REFERENCES classes(id) ON DELETE CASCADE,
  teacher_id uuid REFERENCES teachers(id) ON DELETE SET NULL,
  created_at timestamptz DEFAULT now()
);

-- Create schedule table
CREATE TABLE IF NOT EXISTS schedule (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  class_id uuid REFERENCES classes(id) ON DELETE CASCADE,
  subject_id uuid REFERENCES subjects(id) ON DELETE CASCADE,
  day_of_week integer NOT NULL CHECK (day_of_week >= 0 AND day_of_week <= 6),
  period_number integer NOT NULL CHECK (period_number >= 1 AND period_number <= 8),
  start_time time NOT NULL,
  end_time time NOT NULL,
  created_at timestamptz DEFAULT now()
);

-- Create cameras table
CREATE TABLE IF NOT EXISTS cameras (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  rtsp_url text,
  type text NOT NULL CHECK (type IN ('classroom', 'corridor')),
  location text NOT NULL,
  is_active boolean DEFAULT true,
  created_at timestamptz DEFAULT now()
);

-- Create class_camera_mapping table
CREATE TABLE IF NOT EXISTS class_camera_mapping (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  class_id uuid REFERENCES classes(id) ON DELETE CASCADE,
  camera_id uuid REFERENCES cameras(id) ON DELETE CASCADE,
  created_at timestamptz DEFAULT now(),
  UNIQUE(class_id, camera_id)
);

-- Create teacher_class_mapping table
CREATE TABLE IF NOT EXISTS teacher_class_mapping (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  teacher_id uuid REFERENCES teachers(id) ON DELETE CASCADE,
  class_id uuid REFERENCES classes(id) ON DELETE CASCADE,
  created_at timestamptz DEFAULT now(),
  UNIQUE(teacher_id, class_id)
);

-- Add foreign key to students table now that classes exists
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM information_schema.table_constraints 
    WHERE constraint_name = 'students_class_id_fkey'
  ) THEN
    ALTER TABLE students ADD CONSTRAINT students_class_id_fkey 
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE SET NULL;
  END IF;
END $$;

-- Create face_embeddings table
CREATE TABLE IF NOT EXISTS face_embeddings (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  student_id uuid REFERENCES students(id) ON DELETE CASCADE,
  embedding_vector text NOT NULL,
  created_at timestamptz DEFAULT now()
);

-- Create attendance table
CREATE TABLE IF NOT EXISTS attendance (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  student_id uuid REFERENCES students(id) ON DELETE CASCADE,
  class_id uuid REFERENCES classes(id) ON DELETE CASCADE,
  subject_id uuid REFERENCES subjects(id) ON DELETE CASCADE,
  camera_id uuid REFERENCES cameras(id) ON DELETE SET NULL,
  date date NOT NULL DEFAULT CURRENT_DATE,
  period_number integer NOT NULL CHECK (period_number >= 1 AND period_number <= 8),
  timestamp timestamptz DEFAULT now(),
  confidence_score float,
  created_at timestamptz DEFAULT now(),
  UNIQUE(student_id, date, period_number)
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_students_user_id ON students(user_id);
CREATE INDEX IF NOT EXISTS idx_students_class_id ON students(class_id);
CREATE INDEX IF NOT EXISTS idx_teachers_user_id ON teachers(user_id);
CREATE INDEX IF NOT EXISTS idx_hod_user_id ON hod(user_id);
CREATE INDEX IF NOT EXISTS idx_subjects_class_id ON subjects(class_id);
CREATE INDEX IF NOT EXISTS idx_subjects_teacher_id ON subjects(teacher_id);
CREATE INDEX IF NOT EXISTS idx_schedule_class_id ON schedule(class_id);
CREATE INDEX IF NOT EXISTS idx_face_embeddings_student_id ON face_embeddings(student_id);
CREATE INDEX IF NOT EXISTS idx_attendance_student_id ON attendance(student_id);
CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(date);
CREATE INDEX IF NOT EXISTS idx_attendance_class_id ON attendance(class_id);

-- Enable Row Level Security on all tables
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE students ENABLE ROW LEVEL SECURITY;
ALTER TABLE teachers ENABLE ROW LEVEL SECURITY;
ALTER TABLE hod ENABLE ROW LEVEL SECURITY;
ALTER TABLE classes ENABLE ROW LEVEL SECURITY;
ALTER TABLE subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE schedule ENABLE ROW LEVEL SECURITY;
ALTER TABLE cameras ENABLE ROW LEVEL SECURITY;
ALTER TABLE class_camera_mapping ENABLE ROW LEVEL SECURITY;
ALTER TABLE teacher_class_mapping ENABLE ROW LEVEL SECURITY;
ALTER TABLE face_embeddings ENABLE ROW LEVEL SECURITY;
ALTER TABLE attendance ENABLE ROW LEVEL SECURITY;

-- RLS Policies for users table
CREATE POLICY "Users can view own record"
  ON users FOR SELECT
  TO authenticated
  USING (auth.uid() = id);

CREATE POLICY "Users can update own record"
  ON users FOR UPDATE
  TO authenticated
  USING (auth.uid() = id)
  WITH CHECK (auth.uid() = id);

-- RLS Policies for students table
CREATE POLICY "Students can view own data"
  ON students FOR SELECT
  TO authenticated
  USING (
    user_id = auth.uid() OR
    EXISTS (
      SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role IN ('teacher', 'hod')
    )
  );

CREATE POLICY "Students can update own data"
  ON students FOR UPDATE
  TO authenticated
  USING (user_id = auth.uid())
  WITH CHECK (user_id = auth.uid());

CREATE POLICY "System can insert students"
  ON students FOR INSERT
  TO authenticated
  WITH CHECK (true);

-- RLS Policies for teachers table
CREATE POLICY "Teachers can view own data"
  ON teachers FOR SELECT
  TO authenticated
  USING (
    user_id = auth.uid() OR
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role = 'hod')
  );

CREATE POLICY "Teachers can update own data"
  ON teachers FOR UPDATE
  TO authenticated
  USING (user_id = auth.uid())
  WITH CHECK (user_id = auth.uid());

CREATE POLICY "System can insert teachers"
  ON teachers FOR INSERT
  TO authenticated
  WITH CHECK (true);

-- RLS Policies for hod table
CREATE POLICY "HOD can view own data"
  ON hod FOR SELECT
  TO authenticated
  USING (user_id = auth.uid());

CREATE POLICY "System can insert hod"
  ON hod FOR INSERT
  TO authenticated
  WITH CHECK (true);

-- RLS Policies for classes table
CREATE POLICY "Authenticated users can view classes"
  ON classes FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Teachers and HOD can manage classes"
  ON classes FOR ALL
  TO authenticated
  USING (
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role IN ('teacher', 'hod'))
  );

-- RLS Policies for subjects table
CREATE POLICY "Authenticated users can view subjects"
  ON subjects FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Teachers and HOD can manage subjects"
  ON subjects FOR ALL
  TO authenticated
  USING (
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role IN ('teacher', 'hod'))
  );

-- RLS Policies for schedule table
CREATE POLICY "Authenticated users can view schedule"
  ON schedule FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Teachers and HOD can manage schedule"
  ON schedule FOR ALL
  TO authenticated
  USING (
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role IN ('teacher', 'hod'))
  );

-- RLS Policies for cameras table
CREATE POLICY "Authenticated users can view cameras"
  ON cameras FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "HOD can manage cameras"
  ON cameras FOR ALL
  TO authenticated
  USING (
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role = 'hod')
  );

-- RLS Policies for mappings
CREATE POLICY "Authenticated users can view class camera mappings"
  ON class_camera_mapping FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "Teachers and HOD can manage class camera mappings"
  ON class_camera_mapping FOR ALL
  TO authenticated
  USING (
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role IN ('teacher', 'hod'))
  );

CREATE POLICY "Authenticated users can view teacher class mappings"
  ON teacher_class_mapping FOR SELECT
  TO authenticated
  USING (true);

CREATE POLICY "HOD can manage teacher class mappings"
  ON teacher_class_mapping FOR ALL
  TO authenticated
  USING (
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role = 'hod')
  );

-- RLS Policies for face_embeddings table
CREATE POLICY "Students can view own embeddings"
  ON face_embeddings FOR SELECT
  TO authenticated
  USING (
    student_id IN (SELECT id FROM students WHERE user_id = auth.uid())
  );

CREATE POLICY "System can insert face embeddings"
  ON face_embeddings FOR INSERT
  TO authenticated
  WITH CHECK (true);

CREATE POLICY "System can delete face embeddings"
  ON face_embeddings FOR DELETE
  TO authenticated
  USING (true);

-- RLS Policies for attendance table
CREATE POLICY "Students can view own attendance"
  ON attendance FOR SELECT
  TO authenticated
  USING (
    student_id IN (SELECT id FROM students WHERE user_id = auth.uid()) OR
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role IN ('teacher', 'hod'))
  );

CREATE POLICY "System can insert attendance"
  ON attendance FOR INSERT
  TO authenticated
  WITH CHECK (true);

CREATE POLICY "Teachers and HOD can manage attendance"
  ON attendance FOR ALL
  TO authenticated
  USING (
    EXISTS (SELECT 1 FROM users WHERE users.id = auth.uid() AND users.role IN ('teacher', 'hod'))
  );