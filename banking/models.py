from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.hashers import make_password, check_password
import uuid
import random
import string


class User(AbstractUser):
    phone = models.CharField(max_length=20, blank=True)
    pin_hash = models.CharField(max_length=255, blank=True)
    theme_preference = models.CharField(max_length=10, default='dark')
    profile_picture = models.CharField(max_length=10, default='A', help_text='Initials or emoji')
    created_at = models.DateTimeField(auto_now_add=True)

    def set_pin(self, raw_pin):
        self.pin_hash = make_password(raw_pin)

    def check_pin(self, raw_pin):
        return check_password(raw_pin, self.pin_hash)

    def has_pin(self):
        return bool(self.pin_hash)

    def get_initials(self):
        if self.first_name and self.last_name:
            return f"{self.first_name[0]}{self.last_name[0]}".upper()
        return self.username[:2].upper()


def generate_account_number():
    while True:
        num = ''.join(random.choices(string.digits, k=12))
        if not BankAccount.objects.filter(account_number=num).exists():
            return num


def generate_reference_id():
    return 'TXN' + str(uuid.uuid4()).replace('-', '').upper()[:16]


class BankAccount(models.Model):
    ACCOUNT_TYPES = [
        ('savings', 'Savings'),
        ('current', 'Current'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='accounts')
    account_number = models.CharField(max_length=20, unique=True)
    account_type = models.CharField(max_length=20, choices=ACCOUNT_TYPES, default='savings')
    balance = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.account_number:
            self.account_number = generate_account_number()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.account_number} ({self.get_account_type_display()})"

    def formatted_number(self):
        n = self.account_number
        return f"{n[:4]} {n[4:8]} {n[8:12]}"


class Transaction(models.Model):
    TYPE_CHOICES = [
        ('deposit', 'Deposit'),
        ('withdraw', 'Withdrawal'),
        ('transfer_in', 'Transfer In'),
        ('transfer_out', 'Transfer Out'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    balance_after = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='completed')
    reference_id = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    related_account = models.CharField(max_length=20, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.reference_id:
            self.reference_id = generate_reference_id()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-timestamp']

    def is_credit(self):
        return self.transaction_type in ('deposit', 'transfer_in')

    def is_debit(self):
        return self.transaction_type in ('withdraw', 'transfer_out')


class Transfer(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    sender_account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name='sent_transfers')
    receiver_account = models.ForeignKey(BankAccount, on_delete=models.CASCADE, related_name='received_transfers')
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='completed')
    reference_id = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.reference_id:
            self.reference_id = generate_reference_id()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-timestamp']
