import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';
import './JobSeekerDashboard.css';

const JobSeekerDashboard = () => {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [resumes, setResumes] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [resumeFile, setResumeFile] = useState(null);
  const [uploadMsg, setUploadMsg] = useState('');
  const [showUploadForm, setShowUploadForm] = useState(false);
  const [editingProfile, setEditingProfile] = useState(false);
  const [profileForm, setProfileForm] = useState({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
  });
  const [profileMsg, setProfileMsg] = useState('');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [profileRes, resumesRes, notificationsRes] = await Promise.all([
        axios.get('/api/auth/profile/'),
        axios.get('/api/resumes/'),
        axios.get('/api/jobseeker/notifications/')
      ]);
      
      const profileData = profileRes.data;
      setProfile(profileData);
      setProfileForm({
        first_name: profileData.first_name || '',
        last_name: profileData.last_name || '',
        email: profileData.email || '',
        phone: profileData.phone || '',
      });
      
      setResumes(Array.isArray(resumesRes.data) ? resumesRes.data : []);
      setNotifications(Array.isArray(notificationsRes.data) ? notificationsRes.data : []);
    } catch (err) {
      console.error('Error fetching data:', err);
      setResumes([]);
      setNotifications([]);
    } finally {
      setLoading(false);
    }
  };

  const handleProfileChange = (e) => {
    setProfileForm({ ...profileForm, [e.target.name]: e.target.value });
  };

  const handleProfileSubmit = async (e) => {
    e.preventDefault();
    setProfileMsg('Updating profile...');
    
    try {
      await axios.put('/api/auth/profile/', profileForm);
      setProfileMsg('Profile updated successfully!');
      setEditingProfile(false);
      
      // Refresh data to show updated profile
      await fetchData();
      
      setTimeout(() => {
        setProfileMsg('');
      }, 3000);
    } catch (err) {
      setProfileMsg('Failed to update profile: ' + (err.response?.data?.error || 'Unknown error'));
      setTimeout(() => {
        setProfileMsg('');
      }, 5000);
    }
  };

  const handleResumeChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (file.type === 'application/pdf') {
        setResumeFile(file);
        setUploadMsg('');
      } else {
        setUploadMsg('Please select a PDF file');
        e.target.value = '';
      }
    }
  };

  const handleResumeUpload = async (e) => {
    e.preventDefault();
    if (!resumeFile) {
      setUploadMsg('Please select a file to upload');
      return;
    }
    
    const formData = new FormData();
    formData.append('file', resumeFile);
    setUploadMsg('Uploading and parsing resume...');
    
    try {
      const response = await axios.post('/api/resumes/upload/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setUploadMsg('Resume uploaded successfully! Finding job matches...');
      
      // Update resumes list immediately
      setResumes([response.data.resume]);
      
      setResumeFile(null);
      setShowUploadForm(false);
      
      // Refresh all data to get matches
      await fetchData();
      
      setTimeout(() => {
        setUploadMsg('');
      }, 3000);
    } catch (err) {
      const errorMsg = err.response?.data?.error || 'Unknown error';
      setUploadMsg('Upload failed: ' + errorMsg);
      if (errorMsg.includes('delete your existing resume')) {
        // Show delete option
        setShowUploadForm(false);
      }
      setTimeout(() => {
        setUploadMsg('');
      }, 5000);
    }
  };

  const handleDeleteResume = async (resumeId) => {
    if (window.confirm('Are you sure you want to delete your resume? You will need to upload a new one to match with jobs.')) {
      try {
        await axios.delete(`/api/resumes/${resumeId}/`);
        setUploadMsg('Resume deleted successfully!');
        
        // Update UI immediately
        setResumes([]);
        setShowUploadForm(true);
        
        // Refresh all data
        await fetchData();
        
        setTimeout(() => {
          setUploadMsg('');
        }, 3000);
      } catch (err) {
        setUploadMsg('Failed to delete resume: ' + (err.response?.data?.error || 'Unknown error'));
        setTimeout(() => {
          setUploadMsg('');
        }, 5000);
      }
    }
  };

  const handleMatchAction = async (matchId, action) => {
    try {
      await axios.post(`/api/matches/${matchId}/status/`, { action });
      
      // Update notifications immediately to show acceptance
      const updatedNotifications = notifications.map(notif => {
        if (notif.id === matchId) {
          return {
            ...notif,
            status: action === 'accept' ? 'accepted' : 'rejected'
          };
        }
        return notif;
      });
      setNotifications(updatedNotifications);
      
      // Refresh all data
      await fetchData();
    } catch (err) {
      console.error('Error updating match status:', err);
      alert('Failed to update offer status. Please try again.');
    }
  };

  if (loading) return (
    <div className="loading-container">
      <div className="loading-spinner"></div>
      <div className="loading-text">Loading...</div>
    </div>
  );

  return (
    <div className="jobseeker-dashboard">
      {/* Header */}
      <div className="dashboard-header">
        <h1 className="dashboard-title">
          {profile?.first_name ? (user?.last_login ? `Welcome back, ${profile.first_name}!` : `Welcome, ${profile.first_name}!`) : 'Welcome!'}
        </h1>
        <p className="dashboard-subtitle">Job Seeker Dashboard</p>
      </div>

      {/* Profile Section */}
      <div className="dashboard-section">
        <div className="section-header">
          <h2 className="section-title">Profile Information</h2>
          <button
            onClick={() => setEditingProfile(!editingProfile)}
            className="edit-button"
          >
            {editingProfile ? 'Cancel' : 'Edit Profile'}
          </button>
        </div>
        
        {editingProfile ? (
          <form onSubmit={handleProfileSubmit} className="profile-form">
            <div className="form-grid">
              <div className="form-group">
                <label>First Name *</label>
                <input
                  type="text"
                  name="first_name"
                  value={profileForm.first_name}
                  onChange={handleProfileChange}
                  required
                />
              </div>
              <div className="form-group">
                <label>Last Name *</label>
                <input
                  type="text"
                  name="last_name"
                  value={profileForm.last_name}
                  onChange={handleProfileChange}
                  required
                />
              </div>
              <div className="form-group">
                <label>Email *</label>
                <input
                  type="email"
                  name="email"
                  value={profileForm.email}
                  onChange={handleProfileChange}
                  required
                />
              </div>
              <div className="form-group">
                <label>Phone</label>
                <input
                  type="tel"
                  name="phone"
                  value={profileForm.phone}
                  onChange={handleProfileChange}
                />
              </div>
            </div>
            <div className="form-actions">
              <button type="submit" className="save-button">
                Save Changes
              </button>
              <button
                type="button"
                onClick={() => setEditingProfile(false)}
                className="cancel-button"
              >
                Cancel
              </button>
            </div>
            {profileMsg && (
              <div className={`message ${profileMsg.includes('successfully') ? 'success' : 'error'}`}>
                {profileMsg}
              </div>
            )}
          </form>
        ) : (
          <div className="profile-grid">
            <div className="profile-item">
              <label>Full Name</label>
              <p>{profile?.first_name} {profile?.last_name}</p>
            </div>
            <div className="profile-item">
              <label>Email</label>
              <p>{profile?.email}</p>
            </div>
            <div className="profile-item">
              <label>Phone</label>
              <p>{profile?.phone || 'Not provided'}</p>
            </div>
          </div>
        )}
      </div>

      {/* Resume Section */}
      <div className="dashboard-section">
        <div className="section-header">
          <h2 className="section-title">Your Resume</h2>
          {resumes.length === 0 && (
          <button
              className="upload-button"
              onClick={() => setShowUploadForm(!showUploadForm)}
          >
              Upload Resume
          </button>
          )}
        </div>
        
        {resumes.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">📄</div>
            <h3>No resume uploaded</h3>
            <p>Upload your resume to start matching with job opportunities!</p>
            {showUploadForm && (
              <form onSubmit={handleResumeUpload} className="upload-form">
                <div className="file-input-group">
                  <label>Select PDF Resume</label>
                  <input
                    type="file"
                    accept=".pdf"
                    onChange={handleResumeChange}
                    required
                  />
                </div>
                <button type="submit" className="submit-button">
                  Upload Resume
                </button>
                {uploadMsg && (
                  <div className={`message ${uploadMsg.includes('successfully') ? 'success' : 'error'}`}>
                    {uploadMsg}
                  </div>
                )}
              </form>
            )}
          </div>
        ) : (
          <div className="resume-display">
              {resumes.map((resume) => (
              <div key={resume.id} className="resume-card">
                <div className="resume-header">
                  <div className="resume-info">
                    <h3 className="resume-title">Your Resume</h3>
                    <p className="resume-date">
                        Uploaded: {new Date(resume.created_at).toLocaleDateString()}
                          </p>
                        </div>
                  <div className="resume-actions">
                    <a
                      href={resume.file}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="view-button"
                    >
                      View Resume
                    </a>
                    <button
                      onClick={() => handleDeleteResume(resume.id)}
                      className="delete-button"
                    >
                      Delete Resume
                    </button>
                  </div>
                </div>
                
                {resume.skills && resume.skills.length > 0 && (
                  <div className="resume-skills">
                    <h4>Skills Found:</h4>
                    <div className="skills-tags">
                      {resume.skills.map((skill, index) => (
                        <span key={index} className="skill-tag">
                          {skill}
                        </span>
              ))}
            </div>
          </div>
        )}
            </div>
            ))}
            {uploadMsg && (
              <div className={`message ${uploadMsg.includes('successfully') ? 'success' : 'error'}`}>
                {uploadMsg}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Notifications Section */}
      <div className="dashboard-section">
        <div className="section-header">
          <h2 className="section-title">Notifications</h2>
          <button onClick={fetchData} className="refresh-button">
            Refresh
          </button>
        </div>
        
        {notifications.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">🔔</div>
            <h3>No notifications yet</h3>
            <p>When companies are interested in your resume, you'll see notifications here!</p>
          </div>
        ) : (
          <div className="notifications-list">
            {notifications.map((notification) => (
              <div key={notification.id} className={`notification-card ${notification.type} ${notification.status || ''}`}>
                <div className="notification-header">
                  <div className="notification-icon">
                    {notification.type === 'job_offer' && '💼'}
                    {notification.type === 'job_match' && '🎯'}
                    {notification.type === 'message' && '💬'}
                  </div>
                  <div className="notification-content">
                    <h4 className="notification-title">{notification.title}</h4>
                    <p className="notification-message">{notification.message}</p>
                    <div className="notification-meta">
                      {notification.company_name && (
                        <span className="company-name">{notification.company_name}</span>
                      )}
                      {notification.job_title && (
                        <span className="job-title">{notification.job_title}</span>
                      )}
                      {notification.match_percentage && (
                        <span className="match-percentage">{notification.match_percentage}% match</span>
                      )}
                      <span className="notification-date">
                        {new Date(notification.created_at).toLocaleDateString()}
                      </span>
                    </div>
                  </div>
                </div>
                
                {notification.type === 'job_offer' && !notification.status && (
                  <div className="notification-actions">
                    <button
                      className="accept-button"
                      onClick={() => handleMatchAction(notification.id, 'accept')}
                    >
                      Accept Offer
                    </button>
                    <button
                      className="reject-button"
                      onClick={() => handleMatchAction(notification.id, 'reject')}
                    >
                      Decline Offer
                    </button>
                  </div>
                )}
                {notification.status === 'accepted' && (
                  <div className="notification-status accepted">
                    You accepted this offer
                  </div>
                )}
                {notification.status === 'rejected' && (
                  <div className="notification-status rejected">
                    You declined this offer
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default JobSeekerDashboard; 