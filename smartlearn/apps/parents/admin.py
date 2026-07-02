from django.contrib import admin
from .models import ParentProfile, ParentChildLink, FamilyMessage


class ParentChildLinkInline(admin.TabularInline):
    model = ParentChildLink
    extra = 0
    fields = ['child', 'relationship', 'is_primary', 'is_approved']


@admin.register(ParentProfile)
class ParentProfileAdmin(admin.ModelAdmin):
    list_display = ['parent_id', 'get_full_name', 'occupation', 'get_children_count', 'is_active']
    search_fields = ['parent_id', 'user__first_name', 'user__last_name']
    inlines = [ParentChildLinkInline]

    def get_full_name(self, obj):
        return obj.user.get_full_name()
    get_full_name.short_description = 'Full Name'

    def get_children_count(self, obj):
        return obj.get_children_count()
    get_children_count.short_description = 'Children'


@admin.register(ParentChildLink)
class ParentChildLinkAdmin(admin.ModelAdmin):
    list_display = ['parent', 'child', 'relationship', 'is_primary', 'is_approved', 'linked_at']
    list_filter = ['relationship', 'is_approved', 'is_primary']
    search_fields = ['parent__user__first_name', 'child__student_id']


@admin.register(FamilyMessage)
class FamilyMessageAdmin(admin.ModelAdmin):
    list_display = ['subject', 'parent', 'regarding_child', 'direction', 'is_read', 'created_at']
    list_filter = ['direction', 'is_read']
