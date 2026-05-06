from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User, BankAccount
import re


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    phone = forms.CharField(max_length=20, required=False)
    account_type = forms.ChoiceField(choices=BankAccount.ACCOUNT_TYPES)
    pin = forms.CharField(
        min_length=4, max_length=6,
        widget=forms.PasswordInput(attrs={'placeholder': '4-6 digit PIN', 'inputmode': 'numeric'}),
        help_text='Create a 4-6 digit transaction PIN'
    )
    pin_confirm = forms.CharField(
        min_length=4, max_length=6,
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm PIN', 'inputmode': 'numeric'})
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2', 'account_type', 'pin', 'pin_confirm')

    def clean_pin(self):
        pin = self.cleaned_data.get('pin')
        if not re.match(r'^\d{4,6}$', pin):
            raise forms.ValidationError('PIN must be 4-6 digits only.')
        return pin

    def clean(self):
        cleaned = super().clean()
        pin = cleaned.get('pin')
        pin_confirm = cleaned.get('pin_confirm')
        if pin and pin_confirm and pin != pin_confirm:
            raise forms.ValidationError('PINs do not match.')
        return cleaned


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'placeholder': 'Username', 'autofocus': True}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'placeholder': 'Password'}))


class DepositForm(forms.Form):
    amount = forms.DecimalField(
        max_digits=10, decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01'})
    )
    description = forms.CharField(
        max_length=200, required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Description (optional)'})
    )


class WithdrawForm(forms.Form):
    amount = forms.DecimalField(
        max_digits=10, decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01'})
    )
    pin = forms.CharField(
        min_length=4, max_length=6,
        widget=forms.PasswordInput(attrs={'placeholder': 'Transaction PIN', 'inputmode': 'numeric'})
    )
    description = forms.CharField(
        max_length=200, required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Description (optional)'})
    )


class TransferForm(forms.Form):
    receiver_account_number = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={'placeholder': 'Receiver account number'})
    )
    amount = forms.DecimalField(
        max_digits=10, decimal_places=2,
        min_value=0.01,
        widget=forms.NumberInput(attrs={'placeholder': '0.00', 'step': '0.01'})
    )
    pin = forms.CharField(
        min_length=4, max_length=6,
        widget=forms.PasswordInput(attrs={'placeholder': 'Transaction PIN', 'inputmode': 'numeric'})
    )
    description = forms.CharField(
        max_length=200, required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Description (optional)'})
    )


class PinSetupForm(forms.Form):
    pin = forms.CharField(
        min_length=4, max_length=6,
        widget=forms.PasswordInput(attrs={'placeholder': '4-6 digit PIN', 'inputmode': 'numeric'})
    )
    pin_confirm = forms.CharField(
        min_length=4, max_length=6,
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirm PIN', 'inputmode': 'numeric'})
    )

    def clean_pin(self):
        pin = self.cleaned_data.get('pin')
        if not re.match(r'^\d{4,6}$', pin):
            raise forms.ValidationError('PIN must be 4-6 digits only.')
        return pin

    def clean(self):
        cleaned = super().clean()
        pin = cleaned.get('pin')
        confirm = cleaned.get('pin_confirm')
        if pin and confirm and pin != confirm:
            raise forms.ValidationError('PINs do not match.')
        return cleaned


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone')
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email'}),
            'phone': forms.TextInput(attrs={'placeholder': 'Phone'}),
        }
