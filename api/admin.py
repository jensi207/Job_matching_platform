from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, JobPost, Resume, JobMatch, Message

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'role', 'company_name', 'is_active']
    list_filter = ['role', 'is_active', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'company_name']
    ordering = ['-date_joined']
    
    fieldsets = UserAdmin.fieldsets + (
        ('Job Platform Info', {'fields': ('role', 'phone', 'company_name', 'company_description', 'profile_picture')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Job Platform Info', {'fields': ('role', 'phone', 'company_name', 'company_description', 'profile_picture')}),
    )

@admin.register(JobPost)
class JobPostAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'location', 'job_type', 'is_active', 'created_at']
    list_filter = ['job_type', 'is_active', 'created_at']
    search_fields = ['title', 'company__company_name', 'location']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ['user', 'file', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'user__first_name', 'user__last_name']
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(JobMatch)
class JobMatchAdmin(admin.ModelAdmin):
    list_display = ['job', 'resume', 'match_score', 'created_at']
    list_filter = ['match_score', 'created_at']
    search_fields = ['job__title', 'resume__user__username']
    ordering = ['-match_score']
    readonly_fields = ['created_at']

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'recipient', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['sender__username', 'recipient__username', 'subject']
    ordering = ['-created_at']
    readonly_fields = ['created_at'] 