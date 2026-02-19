import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import { Users, BookOpen, Camera, Video } from 'lucide-react';
import { useNavigate } from '../../hooks/useNavigate';

interface TeacherData {
  teacher: {
    name: string;
  };
  classes: Array<{
    id: string;
    classes: {
      id: string;
      name: string;
      year: number;
      semester: number;
    };
  }>;
  subjects: Array<{
    id: string;
    name: string;
    code: string;
    classes: {
      name: string;
    };
  }>;
}

export function TeacherDashboard() {
  const [data, setData] = useState<TeacherData | null>(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchDashboard();
  }, []);

  async function fetchDashboard() {
    try {
      const response = await api.get('/teacher/dashboard');
      setData(response);
    } catch (error) {
      console.error('Failed to fetch dashboard:', error);
    } finally {
      setLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-600">Loading...</div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center text-red-600">Failed to load dashboard</div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-gray-900">
          Welcome, {data.teacher.name}
        </h1>
        <p className="text-gray-600 mt-1">Teacher Dashboard</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Assigned Classes</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.classes.length}
              </p>
            </div>
            <div className="bg-blue-100 p-3 rounded-lg">
              <Users className="text-blue-600" size={24} />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Subjects</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.subjects.length}
              </p>
            </div>
            <div className="bg-green-100 p-3 rounded-lg">
              <BookOpen className="text-green-600" size={24} />
            </div>
          </div>
        </div>

        <button
          onClick={() => navigate('/teacher/attendance')}
          className="bg-gradient-to-r from-blue-600 to-blue-700 hover:from-blue-700 hover:to-blue-800 text-white rounded-xl shadow-sm p-6 border border-blue-700 transition-all"
        >
          <div className="flex items-center justify-between">
            <div className="text-left">
              <p className="text-sm font-medium text-blue-100">Start Session</p>
              <p className="text-2xl font-bold mt-2">Mark Attendance</p>
            </div>
            <div className="bg-blue-500 p-3 rounded-lg">
              <Video size={24} />
            </div>
          </div>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-xl font-bold text-gray-900 flex items-center gap-2">
              <Users size={24} className="text-blue-600" />
              My Classes
            </h2>
          </div>
          <div className="p-6">
            {data.classes.length > 0 ? (
              <div className="space-y-3">
                {data.classes.map((classItem) => (
                  <div
                    key={classItem.id}
                    className="p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
                    onClick={() => navigate(`/teacher/class/${classItem.classes.id}`)}
                  >
                    <p className="font-semibold text-gray-900">
                      {classItem.classes.name}
                    </p>
                    <p className="text-sm text-gray-600">
                      Year {classItem.classes.year} | Semester {classItem.classes.semester}
                    </p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-center text-gray-500 py-8">No classes assigned yet</p>
            )}
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm border border-gray-200">
          <div className="p-6 border-b border-gray-200">
            <h2 className="text-xl font-bold text-gray-900 flex items-center gap-2">
              <BookOpen size={24} className="text-green-600" />
              My Subjects
            </h2>
          </div>
          <div className="p-6">
            {data.subjects.length > 0 ? (
              <div className="space-y-3">
                {data.subjects.map((subject) => (
                  <div
                    key={subject.id}
                    className="p-4 bg-gray-50 rounded-lg"
                  >
                    <p className="font-semibold text-gray-900">{subject.name}</p>
                    <p className="text-sm text-gray-600">
                      {subject.code} | {subject.classes.name}
                    </p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-center text-gray-500 py-8">No subjects assigned yet</p>
            )}
          </div>
        </div>
      </div>

      <div className="bg-gradient-to-r from-gray-50 to-blue-50 rounded-xl border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Camera size={20} className="text-blue-600" />
          Quick Actions
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button
            onClick={() => navigate('/teacher/attendance')}
            className="bg-white hover:bg-gray-50 border border-gray-200 rounded-lg p-4 text-left transition-colors"
          >
            <p className="font-semibold text-gray-900">Mark Attendance</p>
            <p className="text-sm text-gray-600 mt-1">Start live attendance session</p>
          </button>
          <button
            onClick={() => navigate('/teacher/cameras')}
            className="bg-white hover:bg-gray-50 border border-gray-200 rounded-lg p-4 text-left transition-colors"
          >
            <p className="font-semibold text-gray-900">Manage Cameras</p>
            <p className="text-sm text-gray-600 mt-1">Assign cameras to classes</p>
          </button>
        </div>
      </div>
    </div>
  );
}
