from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
import json

class User(AbstractUser):
    """Custom User model with role-based authentication"""
    ROLE_CHOICES = [
        ('job_seeker', 'Job Seeker'),
        ('company', 'Company'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=15, blank=True, null=True)
    company_name = models.CharField(max_length=100, blank=True, null=True)
    company_description = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    
    def __str__(self):
        if self.role == 'company':
            return f"{self.company_name} ({self.username})"
        return f"{self.get_full_name()} ({self.username})"

class JobPost(models.Model):
    """Job posting model"""
    company = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_posts')
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField()
    location = models.CharField(max_length=100)
    job_type = models.CharField(max_length=50)  # Full-time, Part-time, Internship, etc.
    experience_level = models.CharField(max_length=50)
    education_required = models.CharField(max_length=200)
    skills_required = models.JSONField(default=list)
    stipend = models.CharField(max_length=100, blank=True, null=True)
    deadline = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.title} at {self.company.company_name}"
    
    class Meta:
        ordering = ['-created_at']

class Resume(models.Model):
    """Resume model for job seekers"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resumes')
    file = models.FileField(
        upload_to='resumes/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])]
    )
    parsed_data = models.JSONField(default=dict)
    skills = models.JSONField(default=list)
    education = models.JSONField(default=list)
    experience = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Resume for {self.user.get_full_name()}"
    
    class Meta:
        ordering = ['-created_at']

class JobMatch(models.Model):
    """Model to store job-resume matches"""
    job = models.ForeignKey(JobPost, on_delete=models.CASCADE, related_name='matches')
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='job_matches')
    match_score = models.FloatField()
    matching_skills = models.JSONField(default=list)
    matching_education = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('offered', 'Offered'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    def __str__(self):
        return f"{self.resume.user.get_full_name()} - {self.job.title} ({self.match_score}%)"
    
    class Meta:
        unique_together = ['job', 'resume']
        ordering = ['-match_score']

class Message(models.Model):
    """Message model for communication between companies and job seekers"""
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    subject = models.CharField(max_length=200)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"From {self.sender} to {self.recipient}: {self.subject}"
    
    class Meta:
        ordering = ['-created_at'] 