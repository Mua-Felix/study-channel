from django.contrib import admin
from .models import LiveClass, ClassParticipant, ClassChatMessage, ClassHandRaise

@admin.register(LiveClass)
class LiveClassAdmin(admin.ModelAdmin):
    list_display = ['title', 'course', 'host', 'scheduled_at', 'status', 'participant_count']
    list_filter = ['status', 'course']
    search_fields = ['title', 'course__code', 'host__first_name']
    readonly_fields = ['room_id', 'started_at', 'ended_at']

    def participant_count(self, obj):
        return obj.classparticipant_set.count()


@admin.register(ClassParticipant)
class ClassParticipantAdmin(admin.ModelAdmin):
    list_display = ['user', 'live_class', 'role', 'joined_at', 'left_at']
    list_filter = ['role']


@admin.register(ClassChatMessage)
class ClassChatMessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'live_class', 'message', 'is_pinned', 'created_at']
    list_filter = ['is_pinned']


@admin.register(ClassHandRaise)
class ClassHandRaiseAdmin(admin.ModelAdmin):
    list_display = ['student', 'live_class', 'raised_at', 'acknowledged']
    list_filter = ['acknowledged']

