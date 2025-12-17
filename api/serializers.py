from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, JobPost, Resume, JobMatch, Message

class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'password', 
                 'confirm_password', 'role', 'phone', 'company_name', 'company_description']
        extra_kwargs = {
            'password': {'write_only': True},
            'confirm_password': {'write_only': True}
        }
    
    def validate(self, data):
        # Only validate password if both password and confirm_password are provided
        if 'password' in data and 'confirm_password' in data:
            if data['password'] != data['confirm_password']:
                raise serializers.ValidationError("Passwords don't match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('confirm_password')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user

class ProfileSerializer(serializers.ModelSerializer):
    """Serializer for profile updates (without password validation)"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 
                 'role', 'phone', 'company_name', 'company_description']
        read_only_fields = ['id', 'username', 'role']

class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    username = serializers.CharField()
    password = serializers.CharField()
    
    def validate(self, data):
        user = authenticate(**data)
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Incorrect Credentials")

class JobPostSerializer(serializers.ModelSerializer):
    """Serializer for JobPost model"""
    company_name = serializers.CharField(source='company.company_name', read_only=True)
    
    class Meta:
        model = JobPost
        fields = ['id', 'title', 'description', 'requirements', 'location', 'job_type',
                 'experience_level', 'education_required', 'skills_required', 'stipend',
                 'deadline', 'is_active', 'created_at', 'company_name']
        read_only_fields = ['company', 'created_at']

class ResumeSerializer(serializers.ModelSerializer):
    """Serializer for Resume model"""
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = Resume
        fields = ['id', 'file', 'parsed_data', 'skills', 'education', 'experience',
                 'created_at', 'user_name']
        read_only_fields = ['user', 'parsed_data', 'skills', 'education', 'experience', 'created_at']

class JobMatchSerializer(serializers.ModelSerializer):
    """Serializer for JobMatch model"""
    job_title = serializers.CharField(source='job.title', read_only=True)
    company_name = serializers.CharField(source='job.company.company_name', read_only=True)
    candidate_name = serializers.CharField(source='resume.user.get_full_name', read_only=True)
    
    class Meta:
        model = JobMatch
        fields = ['id', 'job', 'resume', 'match_score', 'matching_skills', 
                 'matching_education', 'created_at', 'job_title', 'company_name', 'candidate_name']
        read_only_fields = ['match_score', 'matching_skills', 'matching_education', 'created_at']

class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model"""
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)
    
    class Meta:
        model = Message
        fields = ['id', 'sender', 'recipient', 'subject', 'content', 'is_read',
                 'created_at', 'sender_name', 'recipient_name']
        read_only_fields = ['sender', 'created_at'] 