import { useAuth } from '../contexts/AuthContext';
import { StudentDashboard } from './student/Dashboard';
import { TeacherDashboard } from './teacher/Dashboard';
import { HODDashboard } from './hod/Dashboard';

export function Dashboard() {
  const { user } = useAuth();

  if (!user) {
    return <div>Please login</div>;
  }

  if (user.role === 'student') {
    return <StudentDashboard />;
  }

  if (user.role === 'teacher') {
    return <TeacherDashboard />;
  }

  if (user.role === 'hod') {
    return <HODDashboard />;
  }

  return <div>Invalid role</div>;
}
