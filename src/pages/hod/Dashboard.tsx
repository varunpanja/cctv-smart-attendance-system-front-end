import { useEffect, useState } from 'react';
import { api } from '../../lib/api';
import { Users, BookOpen, Camera, Video, Search } from 'lucide-react';

interface HODData {
  stats: {
    total_teachers: number;
    total_students: number;
    total_classes: number;
    total_cameras: number;
  };
}

interface Camera {
  id: string;
  name: string;
  type: string;
  location: string;
  is_active: boolean;
}

export function HODDashboard() {
  const [data, setData] = useState<HODData | null>(null);
  const [cameras, setCameras] = useState<Camera[]>([]);
  const [searchRoll, setSearchRoll] = useState('');
  const [searchResult, setSearchResult] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboard();
    fetchCameras();
  }, []);

  async function fetchDashboard() {
    try {
      const response = await api.get('/hod/dashboard');
      setData(response);
    } catch (error) {
      console.error('Failed to fetch dashboard:', error);
    } finally {
      setLoading(false);
    }
  }

  async function fetchCameras() {
    try {
      const response = await api.get('/hod/cameras');
      setCameras(response.cameras);
    } catch (error) {
      console.error('Failed to fetch cameras:', error);
    }
  }

  async function handleSearch() {
    if (!searchRoll.trim()) return;

    try {
      const response = await api.get(`/hod/search-student?roll_number=${searchRoll}`);
      setSearchResult(response.student);
    } catch (error) {
      setSearchResult(null);
      alert('Student not found');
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
        <h1 className="text-3xl font-bold text-gray-900">HOD Dashboard</h1>
        <p className="text-gray-600 mt-1">System Overview and Management</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Teachers</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.stats.total_teachers}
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
              <p className="text-sm font-medium text-gray-600">Students</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.stats.total_students}
              </p>
            </div>
            <div className="bg-green-100 p-3 rounded-lg">
              <BookOpen className="text-green-600" size={24} />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Classes</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.stats.total_classes}
              </p>
            </div>
            <div className="bg-yellow-100 p-3 rounded-lg">
              <Users className="text-yellow-600" size={24} />
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl shadow-sm p-6 border border-gray-200">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">Cameras</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">
                {data.stats.total_cameras}
              </p>
            </div>
            <div className="bg-red-100 p-3 rounded-lg">
              <Camera className="text-red-600" size={24} />
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-bold text-gray-900 flex items-center gap-2">
            <Search size={24} className="text-blue-600" />
            Student Search
          </h2>
        </div>
        <div className="p-6">
          <div className="flex gap-4">
            <input
              type="text"
              value={searchRoll}
              onChange={(e) => setSearchRoll(e.target.value)}
              placeholder="Enter roll number..."
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
            />
            <button
              onClick={handleSearch}
              className="px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition-colors"
            >
              Search
            </button>
          </div>

          {searchResult && (
            <div className="mt-4 p-4 bg-gray-50 rounded-lg">
              <p className="font-semibold text-gray-900">{searchResult.name}</p>
              <p className="text-sm text-gray-600 mt-1">
                Roll: {searchResult.roll_number} | Class: {searchResult.classes?.name || 'N/A'}
              </p>
              <p className="text-sm text-gray-600">Email: {searchResult.users?.email}</p>
            </div>
          )}
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200">
        <div className="p-6 border-b border-gray-200">
          <h2 className="text-xl font-bold text-gray-900 flex items-center gap-2">
            <Camera size={24} className="text-blue-600" />
            Camera Status
          </h2>
        </div>
        <div className="p-6">
          {cameras.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {cameras.map((camera) => (
                <div
                  key={camera.id}
                  className="p-4 border border-gray-200 rounded-lg"
                >
                  <div className="flex items-center justify-between mb-2">
                    <p className="font-semibold text-gray-900">{camera.name}</p>
                    <span
                      className={`px-2 py-1 text-xs font-medium rounded-full ${
                        camera.is_active
                          ? 'bg-green-100 text-green-700'
                          : 'bg-red-100 text-red-700'
                      }`}
                    >
                      {camera.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600">{camera.location}</p>
                  <p className="text-xs text-gray-500 mt-1 capitalize">{camera.type}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-center text-gray-500 py-8">No cameras configured</p>
          )}
        </div>
      </div>
    </div>
  );
}
