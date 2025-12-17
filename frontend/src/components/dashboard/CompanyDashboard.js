import React, { useEffect, useState } from 'react';
import axios from 'axios';
import { useAuth } from '../../contexts/AuthContext';
import './CompanyDashboard.css';

const CompanyDashboard = () => {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [jobsWithMatches, setJobsWithMatches] = useState([]);
  const [loading, setLoading] = useState(true);
  const [jobForm, setJobForm] = useState({
    title: '',
    description: '',
    requirements: '',
    location: '',
    job_type: '',
    experience_level: '',
    education_required: '',
    skills_required: '',
    stipend: '',
    deadline: '',
  });
  const [jobMsg, setJobMsg] = useState('');
  const [showJobForm, setShowJobForm] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [profileRes, jobsWithMatchesRes] = await Promise.all([
        axios.get('/api/auth/profile/'),
        axios.get('/api/company/jobs-with-matches/')
      ]);
      setProfile(profileRes.data);
      setJobsWithMatches(Array.isArray(jobsWithMatchesRes.data) ? jobsWithMatchesRes.data : []);
    } catch (err) {
      console.error('Error fetching data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleJobChange = (e) => {
    setJobForm({ ...jobForm, [e.target.name]: e.target.value });
  };

  const handleJobSubmit = async (e) => {
    e.preventDefault();
    setJobMsg('Posting job...');
    
    try {
      const payload = {
        ...jobForm,
        skills_required: jobForm.skills_required.split(',').map(s => s.trim()).filter(s => s),
      };
      const response = await axios.post('/api/jobs/', payload);
      setJobMsg('Job posted successfully!');
      
      // Refresh data to get the new job with matches
      await fetchData();
      
      // Reset form
      setJobForm({
        title: '',
        description: '',
        requirements: '',
        location: '',
        job_type: '',
        experience_level: '',
        education_required: '',
        skills_required: '',
        stipend: '',
        deadline: '',
      });
      setShowJobForm(false);
      
      // Clear success message after 3 seconds
      setTimeout(() => {
        setJobMsg('');
      }, 3000);
    } catch (err) {
      setJobMsg('Failed to post job: ' + (err.response?.data?.detail || err.response?.data?.error || 'Unknown error'));
      // Clear error message after 5 seconds
      setTimeout(() => {
        setJobMsg('');
      }, 5000);
    }
  };

  const handleSendInterest = async (resumeId, jobId, candidateName) => {
    try {
      await axios.post('/api/company/send-interest/', {
        resume_id: resumeId,
        job_id: jobId,
        message: `Hi ${candidateName}! We are interested in your resume and would like to contact you for further discussion.`
      });
      
      // Refresh data to update the status
      await fetchData();
      
      alert('Interest message sent successfully!');
    } catch (err) {
      alert('Failed to send interest message: ' + (err.response?.data?.error || 'Unknown error'));
    }
  };

  const handleJobStatusChange = async (jobId, isActive) => {
    try {
      await axios.patch(`/api/jobs/${jobId}/`, { is_active: isActive });
      fetchData();
    } catch (err) {
      console.error('Error updating job status:', err);
    }
  };

  if (loading) return (
    <div className="loading-container">
      <div className="loading-spinner"></div>
      <div className="loading-text">Loading...</div>
    </div>
  );

  return (
    <div className="company-dashboard">
      {/* Header */}
      <div className="dashboard-header">
        <h1 className="dashboard-title">
          {profile?.company_name ? (user?.last_login ? `Welcome back, ${profile.company_name}!` : `Welcome, ${profile.company_name}!`) : 'Welcome!'}
        </h1>
        <p className="dashboard-subtitle">Company Dashboard</p>
      </div>

      {/* Company Profile Section */}
      <div className="dashboard-section">
        <h2 className="section-title">Company Information</h2>
        <div className="profile-grid">
          <div className="profile-item">
            <label>Company Name</label>
            <p>{profile?.company_name || 'Not provided'}</p>
          </div>
          <div className="profile-item">
            <label>Contact Person</label>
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
          <div className="profile-item full-width">
            <label>Company Description</label>
            <p>{profile?.company_description || 'No description provided'}</p>
          </div>
        </div>
      </div>

      {/* Job Posting Section */}
      <div className="dashboard-section">
        <div className="section-header">
          <h2 className="section-title">Post a New Job</h2>
          <button
            className={`toggle-button ${showJobForm ? 'active' : ''}`}
            onClick={() => setShowJobForm(!showJobForm)}
          >
            {showJobForm ? 'Cancel' : 'Post New Job'}
          </button>
        </div>
        
        {showJobForm && (
          <form onSubmit={handleJobSubmit} className="job-form">
            <div className="form-grid">
              <div className="form-group">
                <label>Job Title *</label>
                <input
                  type="text"
                  name="title"
                  value={jobForm.title}
                  onChange={handleJobChange}
                  required
                />
              </div>
              <div className="form-group">
                <label>Location *</label>
                <input
                  type="text"
                  name="location"
                  value={jobForm.location}
                  onChange={handleJobChange}
                  required
                />
              </div>
              <div className="form-group">
                <label>Job Type *</label>
              <select
                name="job_type"
                value={jobForm.job_type}
                onChange={handleJobChange}
                required
              >
                <option value="">Select job type</option>
                <option value="Full-time">Full-time</option>
                <option value="Part-time">Part-time</option>
                <option value="Internship">Internship</option>
                <option value="Contract">Contract</option>
                <option value="Freelance">Freelance</option>
              </select>
            </div>
              <div className="form-group">
                <label>Experience Level *</label>
              <select
                name="experience_level"
                value={jobForm.experience_level}
                onChange={handleJobChange}
                required
              >
                <option value="">Select experience level</option>
                <option value="Entry Level">Entry Level</option>
                <option value="Mid Level">Mid Level</option>
                <option value="Senior Level">Senior Level</option>
                <option value="Executive">Executive</option>
              </select>
            </div>
              <div className="form-group">
                <label>Education Required *</label>
              <input
                type="text"
                name="education_required"
                value={jobForm.education_required}
                onChange={handleJobChange}
                placeholder="e.g., B.Tech, MCA, or equivalent"
                required
              />
            </div>
              <div className="form-group">
                <label>Skills Required *</label>
              <input
                type="text"
                name="skills_required"
                value={jobForm.skills_required}
                onChange={handleJobChange}
                placeholder="e.g., Python, React, SQL (comma-separated)"
                required
              />
            </div>
              <div className="form-group">
                <label>Stipend/Salary</label>
              <input
                type="text"
                name="stipend"
                value={jobForm.stipend}
                onChange={handleJobChange}
                placeholder="e.g., $50,000 - $70,000"
              />
            </div>
              <div className="form-group">
                <label>Application Deadline</label>
              <input
                type="date"
                name="deadline"
                value={jobForm.deadline}
                onChange={handleJobChange}
              />
            </div>
          </div>
            <div className="form-group">
              <label>Job Description *</label>
            <textarea
              name="description"
              value={jobForm.description}
              onChange={handleJobChange}
              rows="4"
              placeholder="Describe the role, responsibilities, and what you're looking for..."
              required
            />
          </div>
            <div className="form-group">
              <label>Requirements *</label>
            <textarea
              name="requirements"
              value={jobForm.requirements}
              onChange={handleJobChange}
              rows="3"
              placeholder="List specific requirements, qualifications, and expectations..."
              required
            />
          </div>
            <button type="submit" className="submit-button">
            Post Job
          </button>
          {jobMsg && (
              <div className={`message ${jobMsg.includes('successfully') ? 'success' : 'error'}`}>
              {jobMsg}
            </div>
          )}
        </form>
        )}
      </div>

      {/* Job Posts with Matching Resumes */}
      <div className="dashboard-section">
        <div className="section-header">
          <h2 className="section-title">Your Job Posts & Matching Resumes</h2>
          <button onClick={fetchData} className="refresh-button">
            Refresh
          </button>
        </div>
        
        {jobsWithMatches.length === 0 ? (
          <div className="empty-state">
            <div className="empty-icon">📋</div>
            <h3>No jobs posted yet</h3>
            <p>Post your first job to start receiving matching resumes!</p>
          </div>
        ) : (
          <div className="jobs-container">
            {jobsWithMatches.map((job) => (
              <div key={job.id} className="job-card">
                <div className="job-header">
                  <div className="job-info">
                    <h3 className="job-title">{job.title}</h3>
                    <p className="job-location">{job.location} • {job.job_type}</p>
                    <p className="job-date">
                      Posted: {new Date(job.created_at).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="job-status">
                    <span className={`status-badge ${job.is_active ? 'active' : 'inactive'}`}>
                      {job.is_active ? 'Active' : 'Inactive'}
                    </span>
                    <button
                      onClick={() => handleJobStatusChange(job.id, !job.is_active)}
                      className={`status-button ${job.is_active ? 'deactivate' : 'activate'}`}
                    >
                      {job.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                  </div>
                </div>
                
                <div className="job-details">
                  <div className="detail-item">
                    <span className="detail-label">Experience:</span> {job.experience_level}
                  </div>
                  <div className="detail-item">
                    <span className="detail-label">Education:</span> {job.education_required}
                    </div>
                  <div className="detail-item">
                    <span className="detail-label">Skills:</span> {job.skills_required?.length || 0} required
                  </div>
                </div>

                {/* Matching Resumes */}
                <div className="matching-resumes">
                  <h4 className="resumes-title">
                    Matching Resumes ({job.matching_resumes.length})
                  </h4>
                  
                  {job.matching_resumes.length === 0 ? (
                    <div className="no-matches">
                      <p>No matching resumes yet. When job seekers upload resumes that match your requirements, they will appear here.</p>
                    </div>
                  ) : (
                    <div className="resumes-list">
                      {job.matching_resumes
                        // Filter out duplicate resumes based on resume_id
                        .filter((resume, index, self) => 
                          index === self.findIndex((r) => r.resume_id === resume.resume_id)
                        )
                        .map((resume) => (
                          <div key={resume.resume_id} className="resume-card">
                            <div className="resume-header">
                              <div className="resume-info">
                                <h5 className="candidate-name">{resume.candidate_name}</h5>
                                <p className="candidate-email">{resume.candidate_email}</p>
                              </div>
                              <div className="match-score">
                                <div className="score-circle">
                                  <span className="score-number">{resume.match_percentage}%</span>
                                </div>
                                <p className="score-label">Match</p>
                              </div>
                            </div>
                            
                            <div className="resume-details">
                              <div className="matching-skills">
                                <h6>Matching Skills:</h6>
                                <div className="skills-tags">
                                  {resume.matching_skills && resume.matching_skills.length > 0 ? (
                                    resume.matching_skills.map((skill, index) => (
                                      <span key={index} className="skill-tag">
                                        {skill}
                          </span>
                        ))
                      ) : (
                                  <span className="no-skills">No matching skills</span>
                      )}
                    </div>
                  </div>
                </div>

                          <div className="resume-actions">
                            {resume.status === 'pending' && (
                    <button
                                className="interest-button"
                                onClick={() => handleSendInterest(resume.resume_id, job.id, resume.candidate_name)}
                    >
                                Interested
                    </button>
                  )}
                            {resume.status === 'offered' && (
                              <span className="status-message offered">Offer Sent - Waiting for Response</span>
                  )}
                            {resume.status === 'accepted' && (
                              <span className="status-message accepted">Offer Accepted</span>
                  )}
                            {resume.status === 'rejected' && (
                              <span className="status-message rejected">Offer Rejected</span>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default CompanyDashboard; 