import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';

const Register = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const params = new URLSearchParams(location.search);
  const initialRole = params.get('role') || 'job_seeker';

  const [form, setForm] = useState({
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    password: '',
    confirm_password: '',
    role: initialRole,
    company_name: '',
    company_description: '',
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setForm((f) => ({ ...f, role: initialRole }));
  }, [initialRole]);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleRoleChange = (role) => {
    setForm((f) => ({ ...f, role }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await axios.post('/api/auth/register/', form);
      login(res.data.user, { access: res.data.access, refresh: res.data.refresh });
      if (res.data.user.role === 'job_seeker') {
        navigate('/job-seeker-dashboard');
      } else {
        navigate('/company-dashboard');
      }
    } catch (err) {
      // Try to extract all error messages
      const data = err.response?.data;
      if (typeof data === 'object' && data !== null) {
        const messages = Object.values(data)
          .flat()
          .join(' ');
        setError(messages || 'Registration failed');
      } else {
        setError('Registration failed');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-100">
      <form onSubmit={handleSubmit} className="bg-white p-8 rounded shadow-md w-96">
        <h2 className="text-2xl font-bold mb-6 text-center">Register</h2>
        {error && <div className="mb-4 text-red-600">{error}</div>}
        <div className="flex gap-4 mb-4 justify-center">
          <button
            type="button"
            className={`px-4 py-2 rounded ${form.role === 'job_seeker' ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}
            onClick={() => handleRoleChange('job_seeker')}
          >
            Job Seeker
          </button>
          <button
            type="button"
            className={`px-4 py-2 rounded ${form.role === 'company' ? 'bg-purple-600 text-white' : 'bg-gray-200'}`}
            onClick={() => handleRoleChange('company')}
          >
            Company
          </button>
        </div>
        <div className="mb-3">
          <label className="block mb-1">Username</label>
          <input type="text" name="username" value={form.username} onChange={handleChange} className="w-full px-3 py-2 border rounded" required />
        </div>
        <div className="mb-3">
          <label className="block mb-1">Email</label>
          <input type="email" name="email" value={form.email} onChange={handleChange} className="w-full px-3 py-2 border rounded" required />
        </div>
        <div className="mb-3 flex gap-2">
          <div className="w-1/2">
            <label className="block mb-1">First Name</label>
            <input type="text" name="first_name" value={form.first_name} onChange={handleChange} className="w-full px-3 py-2 border rounded" required />
          </div>
          <div className="w-1/2">
            <label className="block mb-1">Last Name</label>
            <input type="text" name="last_name" value={form.last_name} onChange={handleChange} className="w-full px-3 py-2 border rounded" required />
          </div>
        </div>
        {form.role === 'company' && (
          <>
            <div className="mb-3">
              <label className="block mb-1">Company Name</label>
              <input type="text" name="company_name" value={form.company_name} onChange={handleChange} className="w-full px-3 py-2 border rounded" required />
            </div>
            <div className="mb-3">
              <label className="block mb-1">Company Description</label>
              <textarea name="company_description" value={form.company_description} onChange={handleChange} className="w-full px-3 py-2 border rounded" rows={2} />
            </div>
          </>
        )}
        <div className="mb-3">
          <label className="block mb-1">Password</label>
          <input type="password" name="password" value={form.password} onChange={handleChange} className="w-full px-3 py-2 border rounded" required />
        </div>
        <div className="mb-6">
          <label className="block mb-1">Confirm Password</label>
          <input type="password" name="confirm_password" value={form.confirm_password} onChange={handleChange} className="w-full px-3 py-2 border rounded" required />
        </div>
        <button
          type="submit"
          className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700 transition"
          disabled={loading}
        >
          {loading ? 'Registering...' : 'Register'}
        </button>
        <div className="mt-4 text-center text-gray-500">
          Already have an account?{' '}
          <button type="button" className="text-blue-600 underline" onClick={() => navigate('/login')}>Login</button>
        </div>
      </form>
    </div>
  );
};

export default Register; 