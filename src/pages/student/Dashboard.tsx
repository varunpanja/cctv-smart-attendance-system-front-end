import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import { Calendar, TrendingUp, BookOpen, Clock } from 'lucide-react';

interface StudentData {
  student: {
    name: string;
    roll_number: string;
    classes: {
      name: string;
    };
  };
  stats: {
    total_classes: number;
    classes_this_month: number;
  };
  today_schedule: Array<{
    period_number: number;
    start_time: string;
    end_time: string;
    subjects: {
      name: string;
      code: string;
    };
  }>;
}

export function StudentDashboard() {
  const [data, setData] = useState<StudentData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboard();
  }, []);

  async function fetchDashboard() {
    try {
      const response = await api.get('/student/dashboard');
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
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">
            Welcome, {data.student.name}
          </h1>
          <p className="text-gray-600 mt-1">
            Roll Number: {data.student.roll_number} | Class: {data.student.classes?.name || 'Not Assigned'}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Total Classes</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.stats.total_classes}
              </p>
            </div>
            <div className="bg-blue-100 p-3 rounded-lg">
              <Calendar className="text-blue-600" size={24} />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">This Month</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.stats.classes_this_month}
              </p>
            </div>
            <div className="bg-green-100 p-3 rounded-lg">
              <TrendingUp className="text-green-600" size={24} />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Attendance Rate</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.stats.total_classes > 0 ? '100%' : '0%'}
              </p>
            </div>
            <div className="bg-yellow-100 p-3 rounded-lg">
              <BookOpen className="text-yellow-600" size={24} />
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-bold text-gray-900 flex items-center gap-2">
            <Clock size={24} className="text-blue-600" />
            Today's Schedule
          </h2>
        </div>
        <div className="p-6">
          {data.today_schedule.length > 0 ? (
            <div className="space-y-3">
              {data.today_schedule.map((schedule) => (
                <div
                  key={schedule.period_number}
                  className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
                >
                  <div>
                    <p className="font-semibold text-gray-900">
                      {schedule.subjects.name}
                    </p>
                    <p className="text-sm text-gray-600">
                      Period {schedule.period_number} | {schedule.subjects.code}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-medium text-gray-900">
                      {schedule.start_time} - {schedule.end_time}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-center text-gray-500 py-8">No classes scheduled for today</p>
          )}
        </div>
      </div>
    </div>
  );
}
