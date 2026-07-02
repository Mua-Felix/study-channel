from django.contrib import admin
from .models import AIConversation, AIMessage


@admin.register(AIConversation)
class AIConversationAdmin(admin.ModelAdmin):
    list_display = ['user', 'feature', 'title', 'course', 'created_at', 'is_active']
    list_filter = ['feature', 'is_active']
    search_fields = ['user__username', 'title']


@admin.register(AIMessage)
class AIMessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'role', 'tokens_used', 'created_at']
    list_filter = ['role']
    readonly_fields = ['created_at']
