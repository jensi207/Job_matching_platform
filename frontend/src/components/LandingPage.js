import React from 'react';
import { useNavigate } from 'react-router-dom';

const LandingPage = () => {
  const navigate = useNavigate();

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gradient-to-br from-blue-100 to-purple-100">
      <h1 className="text-4xl font-bold mb-4">Job Platform</h1>
      <p className="mb-8 text-lg text-gray-700">Connecting Job Seekers and Companies</p>
      <div className="bg-white p-8 rounded-lg shadow-md flex flex-col items-center">
        <p className="mb-4 text-xl font-semibold">Who are you?</p>
        <div className="flex gap-6">
          <button
            className="px-6 py-3 bg-blue-600 text-white rounded hover:bg-blue-700 transition"
            onClick={() => navigate('/register?role=job_seeker')}
          >
            I am a Job Seeker
          </button>
          <button
            className="px-6 py-3 bg-purple-600 text-white rounded hover:bg-purple-700 transition"
            onClick={() => navigate('/register?role=company')}
          >
            I am a Company Hiring
          </button>
        </div>
        <div className="mt-6 text-gray-500">
          Already have an account?{' '}
          <button className="text-blue-600 underline" onClick={() => navigate('/login')}>Login</button>
        </div>
      </div>
    </div>
  );
};

export default LandingPage; 