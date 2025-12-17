import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';

const Navbar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const getDashboardLink = () => {
    return user?.role === 'job_seeker' ? '/job-seeker-dashboard' : '/company-dashboard';
  };

  return (
    <nav className="bg-white shadow-lg">
      <div className="max-w-6xl mx-auto px-4">
        <div className="flex justify-between items-center py-4">
          <div className="flex items-center">
            <h1 className="text-xl font-bold text-gray-800">Job Platform</h1>
          </div>
          
          <div className="flex items-center space-x-4">
            <span className="text-gray-600">
              Welcome, {user?.first_name || user?.username}!
            </span>
            <button
              onClick={() => navigate(getDashboardLink())}
              className="text-blue-600 hover:text-blue-800"
            >
              Dashboard
            </button>
            <button
              onClick={handleLogout}
              className="bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700 transition"
            >
              Logout
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar; 