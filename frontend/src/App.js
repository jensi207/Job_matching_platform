import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import LandingPage from './components/LandingPage';
import Login from './components/auth/Login';
import Register from './components/auth/Register';
import JobSeekerDashboard from './components/dashboard/JobSeekerDashboard';
import CompanyDashboard from './components/dashboard/CompanyDashboard';
import Navbar from './components/common/Navbar';

// Protected Route Component
const ProtectedRoute = ({ children, allowedRoles }) => {
  const { user, isAuthenticated } = useAuth();
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }
  
  if (allowedRoles && !allowedRoles.includes(user?.role)) {
    return <Navigate to="/" replace />;
  }
  
  return children;
};

// Main App Component
const AppContent = () => {
  const { isAuthenticated, user } = useAuth();

  return (
    <Router>
      {isAuthenticated && <Navbar />}
      <div className="min-h-screen bg-gray-50">
        <Routes>
          <Route path="/" element={
            isAuthenticated ? (
              user?.role === 'job_seeker' ? 
                <Navigate to="/job-seeker-dashboard" replace /> : 
                <Navigate to="/company-dashboard" replace />
            ) : (
              <LandingPage />
            )
          } />
          
          <Route path="/login" element={
            isAuthenticated ? 
              <Navigate to="/" replace /> : 
              <Login />
          } />
          
          <Route path="/register" element={
            isAuthenticated ? 
              <Navigate to="/" replace /> : 
              <Register />
          } />
          
          <Route path="/job-seeker-dashboard" element={
            <ProtectedRoute allowedRoles={['job_seeker']}>
              <JobSeekerDashboard />
            </ProtectedRoute>
          } />
          
          <Route path="/company-dashboard" element={
            <ProtectedRoute allowedRoles={['company']}>
              <CompanyDashboard />
            </ProtectedRoute>
          } />
        </Routes>
      </div>
    </Router>
  );
};

// App with Auth Provider
const App = () => {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
};

export default App; 