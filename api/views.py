from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404
from django.db.models import Q
import os
import json

from .models import User, JobPost, Resume, JobMatch, Message
from .serializers import (
    UserSerializer, LoginSerializer, JobPostSerializer, ResumeSerializer,
    JobMatchSerializer, MessageSerializer, ProfileSerializer
)

# Import our existing parsers
import sys
sys.path.append('.')
from resume_parser import ResumeParser
from resume_matcher import ResumeMatcher

class RegisterView(APIView):
    """User registration endpoint"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    """User login endpoint"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class UserProfileView(APIView):
    """Get and update user profile"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        serializer = ProfileSerializer(request.user)
        return Response(serializer.data)
    
    def put(self, request):
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class JobPostView(generics.ListCreateAPIView):
    """Job posting endpoints"""
    serializer_class = JobPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'company':
            return JobPost.objects.filter(company=self.request.user)
        return JobPost.objects.filter(is_active=True)
    
    def perform_create(self, serializer):
        serializer.save(company=self.request.user)

class JobPostDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Individual job post endpoints"""
    serializer_class = JobPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'company':
            return JobPost.objects.filter(company=self.request.user)
        return JobPost.objects.filter(is_active=True)

class ResumeUploadView(APIView):
    """Resume upload and parsing endpoint"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        if request.user.role != 'job_seeker':
            return Response({'error': 'Only job seekers can upload resumes'}, 
                          status=status.HTTP_403_FORBIDDEN)
        
        # Restrict to one resume per user
        if Resume.objects.filter(user=request.user).exists():
            return Response({'error': 'You can only upload one resume. Please delete your existing resume before uploading a new one.'}, status=status.HTTP_400_BAD_REQUEST)
        
        if 'file' not in request.FILES:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        file = request.FILES['file']
        if not file.name.endswith('.pdf'):
            return Response({'error': 'Only PDF files are allowed'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Save resume file
        resume = Resume.objects.create(
            user=request.user,
            file=file
        )
        
        try:
            resume_parser = ResumeParser()
            parsed_data = resume_parser.parse_resume(resume.file.path)
            
            # Update resume with parsed data
            resume.parsed_data = parsed_data
            resume.skills = parsed_data.get('skills', [])
            resume.education = parsed_data.get('education', [])
            resume.experience = parsed_data.get('experience_titles', [])
            resume.save()
            
            # Find matching jobs
            self.find_matching_jobs(resume)
            
            return Response({
                'message': 'Resume uploaded and parsed successfully',
                'resume': ResumeSerializer(resume).data
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            resume.delete()
            return Response({'error': f'Error parsing resume: {str(e)}'}, 
                          status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def find_matching_jobs(self, resume):
        """Find matching jobs for the uploaded resume"""
        try:
            matcher = ResumeMatcher()
            active_jobs = JobPost.objects.filter(is_active=True)
            
            for job in active_jobs:
                # Create job data in the format expected by our matcher
                job_data = {
                    'job_title': job.title,
                    'company_name': job.company.company_name,
                    'education': job.education_required,
                    'skills': job.skills_required,
                    'experience': job.experience_level
                }
                
                # Calculate match score
                match_result = matcher.calculate_match_score(
                    resume.parsed_data, job_data
                )
                
                # Create job match if score is above threshold
                if match_result['match_score'] > 20:  # 20% threshold
                    JobMatch.objects.create(
                        job=job,
                        resume=resume,
                        match_score=match_result['match_score'],
                        matching_skills=match_result['matching_skills'],
                        matching_education=match_result['matching_education']
                    )
        except Exception as e:
            print(f"Error finding matching jobs: {str(e)}")

class ResumeListView(generics.ListAPIView):
    """List resumes for job seekers"""
    serializer_class = ResumeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'job_seeker':
            return Resume.objects.filter(user=self.request.user)
        return Resume.objects.none()

class JobMatchView(generics.ListAPIView):
    """List job matches"""
    serializer_class = JobMatchSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.role == 'job_seeker':
            return JobMatch.objects.filter(resume__user=self.request.user)
        elif self.request.user.role == 'company':
            return JobMatch.objects.filter(job__company=self.request.user)
        return JobMatch.objects.none()

class MessageView(generics.ListCreateAPIView):
    """Message endpoints"""
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Message.objects.filter(
            Q(sender=self.request.user) | Q(recipient=self.request.user)
        )
    
    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)

class MessageDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Individual message endpoints"""
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Message.objects.filter(
            Q(sender=self.request.user) | Q(recipient=self.request.user)
        )
    
    def put(self, request, *args, **kwargs):
        message = self.get_object()
        if message.recipient == request.user:
            message.is_read = True
            message.save()
        return Response(MessageSerializer(message).data)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    """Get dashboard statistics"""
    if request.user.role == 'job_seeker':
        stats = {
            'resumes_count': Resume.objects.filter(user=request.user).count(),
            'job_matches_count': JobMatch.objects.filter(resume__user=request.user).count(),
            'unread_messages_count': Message.objects.filter(
                recipient=request.user, is_read=False
            ).count(),
        }
    else:  # company
        stats = {
            'job_posts_count': JobPost.objects.filter(company=request.user).count(),
            'active_jobs_count': JobPost.objects.filter(company=request.user, is_active=True).count(),
            'resume_matches_count': JobMatch.objects.filter(job__company=request.user).count(),
            'unread_messages_count': Message.objects.filter(
                recipient=request.user, is_read=False
            ).count(),
        }
    
    return Response(stats)

class JobMatchStatusUpdateView(APIView):
    """Update status of a job match (offer, accept, reject)"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        match = get_object_or_404(JobMatch, pk=pk)
        user = request.user
        action = request.data.get('action')
        # Company can send offer
        if user.role == 'company' and match.job.company == user and action == 'offer':
            if match.status == 'pending':
                match.status = 'offered'
                match.save()
                return Response({'status': 'offered'}, status=200)
            return Response({'error': 'Already offered or responded'}, status=400)
        # Job seeker can accept/reject
        elif user.role == 'job_seeker' and match.resume.user == user and match.status == 'offered':
            if action == 'accept':
                match.status = 'accepted'
                match.save()
                return Response({'status': 'accepted'}, status=200)
            elif action == 'reject':
                match.status = 'rejected'
                match.save()
                return Response({'status': 'rejected'}, status=200)
            else:
                return Response({'error': 'Invalid action'}, status=400)
        return Response({'error': 'Not allowed or invalid status'}, status=403) 

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def company_job_posts_with_matches(request):
    """Get company's job posts with matching resumes and percentages"""
    if request.user.role != 'company':
        return Response({'error': 'Only companies can access this endpoint'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    job_posts = JobPost.objects.filter(company=request.user)
    result = []
    
    for job_post in job_posts:
        # Get all resumes in the system
        all_resumes = Resume.objects.all()
        job_data = {
            'id': job_post.id,
            'title': job_post.title,
            'description': job_post.description,
            'requirements': job_post.requirements,
            'location': job_post.location,
            'job_type': job_post.job_type,
            'experience_level': job_post.experience_level,
            'education_required': job_post.education_required,
            'skills_required': job_post.skills_required,
            'stipend': job_post.stipend,
            'deadline': job_post.deadline,
            'is_active': job_post.is_active,
            'created_at': job_post.created_at,
            'matching_resumes': []
        }
        
        # Calculate match for each resume
        for resume in all_resumes:
            # Check if there's already a JobMatch record
            existing_match = JobMatch.objects.filter(job=job_post, resume=resume).first()
            
            if existing_match:
                match_score = existing_match.match_score
                matching_skills = existing_match.matching_skills
                status = existing_match.status
            else:
                # Calculate new match
                try:
                    matcher = ResumeMatcher()
                    job_data_for_matching = {
                        'job_title': job_post.title,
                        'company_name': job_post.company.company_name,
                        'education': job_post.education_required,
                        'skills': job_post.skills_required,
                        'experience': job_post.experience_level
                    }
                    
                    match_result = matcher.calculate_match_score(
                        resume.parsed_data, job_data_for_matching
                    )
                    match_score = match_result['match_score']
                    matching_skills = match_result['matching_skills']
                    
                    # Create JobMatch if score is above threshold
                    if match_score > 20:
                        JobMatch.objects.create(
                            job=job_post,
                            resume=resume,
                            match_score=match_score,
                            matching_skills=matching_skills,
                            matching_education=match_result['matching_education']
                        )
                        status = 'pending'
                    else:
                        status = None
                        
                except Exception as e:
                    match_score = 0
                    matching_skills = []
                    status = None
            
            # Only include resumes with match score above threshold
            if match_score > 20:
                job_data['matching_resumes'].append({
                    'resume_id': resume.id,
                    'candidate_name': resume.user.get_full_name() or resume.user.username,
                    'candidate_email': resume.user.email,
                    'match_percentage': round(match_score, 1),
                    'matching_skills': matching_skills,
                    'status': status,
                    'resume_file': resume.file.url if resume.file else None
                })
        
        # Sort by match percentage (highest first)
        job_data['matching_resumes'].sort(key=lambda x: x['match_percentage'], reverse=True)
        result.append(job_data)
    
    return Response(result)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def job_seeker_notifications(request):
    """Get notifications for job seekers (matches, offers, messages)"""
    if request.user.role != 'job_seeker':
        return Response({'error': 'Only job seekers can access this endpoint'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    notifications = []
    
    # Get job matches for this user's resume
    user_resume = Resume.objects.filter(user=request.user).first()
    if user_resume:
        job_matches = JobMatch.objects.filter(resume=user_resume)
        
        for match in job_matches:
            if match.status == 'offered':
                notifications.append({
                    'type': 'job_offer',
                    'id': match.id,
                    'title': f"{match.job.company.company_name} is interested in your resume!",
                    'message': f"Company {match.job.company.company_name} wants to contact you for the position of {match.job.title}",
                    'job_title': match.job.title,
                    'company_name': match.job.company.company_name,
                    'match_percentage': round(match.match_score, 1),
                    'created_at': match.created_at,
                    'is_read': False
                })
            elif match.status == 'pending':
                notifications.append({
                    'type': 'job_match',
                    'id': match.id,
                    'title': f"New job match: {match.job.title}",
                    'message': f"Your resume matches {match.job.company.company_name}'s job posting for {match.job.title}",
                    'job_title': match.job.title,
                    'company_name': match.job.company.company_name,
                    'match_percentage': round(match.match_score, 1),
                    'created_at': match.created_at,
                    'is_read': False
                })
    
    # Get unread messages
    unread_messages = Message.objects.filter(recipient=request.user, is_read=False)
    for message in unread_messages:
        notifications.append({
            'type': 'message',
            'id': message.id,
            'title': f"New message from {message.sender.company_name or message.sender.username}",
            'message': message.content[:100] + "..." if len(message.content) > 100 else message.content,
            'sender_name': message.sender.company_name or message.sender.username,
            'subject': message.subject,
            'created_at': message.created_at,
            'is_read': False
        })
    
    # Sort by creation date (newest first)
    notifications.sort(key=lambda x: x['created_at'], reverse=True)
    
    return Response(notifications)

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def send_interest_message(request):
    """Send an interest message from company to job seeker"""
    if request.user.role != 'company':
        return Response({'error': 'Only companies can send interest messages'}, 
                       status=status.HTTP_403_FORBIDDEN)
    
    resume_id = request.data.get('resume_id')
    job_id = request.data.get('job_id')
    message_content = request.data.get('message', 'We are interested in your resume and would like to contact you!')
    
    if not resume_id or not job_id:
        return Response({'error': 'resume_id and job_id are required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    try:
        resume = Resume.objects.get(id=resume_id)
        job = JobPost.objects.get(id=job_id, company=request.user)
        
        # Create message
        message = Message.objects.create(
            sender=request.user,
            recipient=resume.user,
            subject=f"Interest in your resume for {job.title}",
            content=message_content
        )
        
        # Update job match status to offered
        job_match = JobMatch.objects.get(job=job, resume=resume)
        job_match.status = 'offered'
        job_match.save()
        
        return Response({
            'message': 'Interest message sent successfully',
            'message_id': message.id
        }, status=status.HTTP_201_CREATED)
        
    except (Resume.DoesNotExist, JobPost.DoesNotExist, JobMatch.DoesNotExist):
        return Response({'error': 'Invalid resume or job'}, 
                       status=status.HTTP_404_NOT_FOUND) 