import { AuthProvider, useAuth } from './contexts/AuthContext';
import { Router } from './components/Router';
import { Layout } from './components/Layout';
import { Login } from './pages/Login';
import { Signup } from './pages/Signup';
import { Dashboard } from './pages/Dashboard';
import { useEffect } from 'react';
import { useNavigate } from './hooks/useNavigate';

function AppContent() {
  const { user, loading } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    if (!loading && !user && window.location.pathname === '/') {
      navigate('/login');
    }
  }, [user, loading]);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-100 flex items-center justify-center">
        <div className="text-gray-600">Loading...</div>
      </div>
    );
  }

  return (
    <Layout>
      <Router
        routes={[
          { path: '/login', element: <Login /> },
          { path: '/signup', element: <Signup /> },
          { path: '/dashboard', element: <Dashboard /> },
          { path: '/', element: user ? <Dashboard /> : <Login /> },
        ]}
      />
    </Layout>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
