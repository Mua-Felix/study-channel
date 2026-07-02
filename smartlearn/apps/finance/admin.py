from django.contrib import admin
from .models import Payment, FeeStructure

@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = ['name', 'amount', 'currency', 'level', 'academic_year', 'is_active']
    list_filter = ['is_active', 'academic_year']

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['receipt_id', 'user', 'amount', 'payment_method', 'status', 'created_at']
    list_filter = ['status', 'payment_method']
    search_fields = ['receipt_id', 'user__email', 'user__first_name']
    readonly_fields = ['receipt_id', 'created_at']
