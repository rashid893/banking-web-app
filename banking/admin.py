from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, BankAccount, Transaction, Transfer

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff')
    fieldsets = UserAdmin.fieldsets + (
        ('Banking', {'fields': ('phone', 'pin_hash', 'theme_preference')}),
    )

@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ('account_number', 'user', 'account_type', 'balance', 'is_active', 'created_at')
    list_filter = ('account_type', 'is_active')
    search_fields = ('account_number', 'user__username')

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('reference_id', 'account', 'transaction_type', 'amount', 'status', 'timestamp')
    list_filter = ('transaction_type', 'status')
    search_fields = ('reference_id', 'account__account_number')

@admin.register(Transfer)
class TransferAdmin(admin.ModelAdmin):
    list_display = ('reference_id', 'sender_account', 'receiver_account', 'amount', 'status', 'timestamp')
