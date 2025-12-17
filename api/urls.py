from django.urls import path
from .views import (
    RegisterView, LoginView, UserProfileView, JobPostView, JobPostDetailView,
    ResumeUploadView, ResumeListView, JobMatchView, MessageView, MessageDetailView,
    dashboard_stats, JobMatchStatusUpdateView, company_job_posts_with_matches,
    job_seeker_notifications, send_interest_message
)

urlpatterns = [
    # Authentication
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/profile/', UserProfileView.as_view(), name='profile'),
    
    # Job Posts
    path('jobs/', JobPostView.as_view(), name='jobs'),
    path('jobs/<int:pk>/', JobPostDetailView.as_view(), name='job-detail'),
    
    # Resumes
    path('resumes/upload/', ResumeUploadView.as_view(), name='resume-upload'),
    path('resumes/', ResumeListView.as_view(), name='resumes'),
    
    # Job Matches
    path('matches/', JobMatchView.as_view(), name='matches'),
    path('matches/<int:pk>/status/', JobMatchStatusUpdateView.as_view(), name='jobmatch-status'),
    
    # Messages
    path('messages/', MessageView.as_view(), name='messages'),
    path('messages/<int:pk>/', MessageDetailView.as_view(), name='message-detail'),
    
    # Dashboard
    path('dashboard/stats/', dashboard_stats, name='dashboard-stats'),
    
    # Company specific endpoints
    path('company/jobs-with-matches/', company_job_posts_with_matches, name='company-jobs-with-matches'),
    path('company/send-interest/', send_interest_message, name='send-interest'),
    
    # Job seeker specific endpoints
    path('jobseeker/notifications/', job_seeker_notifications, name='jobseeker-notifications'),
] 