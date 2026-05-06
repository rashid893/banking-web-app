from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction as db_transaction
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from django.db.models import Sum, Q
from datetime import timedelta, date
import json
from decimal import Decimal

from .models import User, BankAccount, Transaction, Transfer
from .forms import (
    RegisterForm, LoginForm, DepositForm,
    WithdrawForm, TransferForm, PinSetupForm, ProfileForm
)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_pin(form.cleaned_data['pin'])
            user.save()
            BankAccount.objects.create(
                user=user,
                account_type=form.cleaned_data['account_type']
            )
            login(request, user)
            messages.success(request, f'Welcome to NexusBank, {user.first_name}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'banking/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect(request.GET.get('next', 'dashboard'))
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'banking/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out securely.')
    return redirect('login')


@login_required
def dashboard_view(request):
    account = get_object_or_404(BankAccount, user=request.user)
    recent_txns = account.transactions.all()[:5]

    # Stats
    total_deposits = account.transactions.filter(
        transaction_type='deposit', status='completed'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_withdrawals = account.transactions.filter(
        transaction_type='withdraw', status='completed'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_transfers_out = account.transactions.filter(
        transaction_type='transfer_out', status='completed'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    # Monthly data for charts (last 6 months)
    today = date.today()
    monthly_data = []
    for i in range(5, -1, -1):
        month_start = (today.replace(day=1) - timedelta(days=i*30)).replace(day=1)
        if month_start.month == 12:
            month_end = month_start.replace(year=month_start.year+1, month=1, day=1)
        else:
            month_end = month_start.replace(month=month_start.month+1, day=1)

        deposits = account.transactions.filter(
            transaction_type='deposit',
            timestamp__date__gte=month_start,
            timestamp__date__lt=month_end
        ).aggregate(total=Sum('amount'))['total'] or 0

        withdrawals = account.transactions.filter(
            transaction_type__in=['withdraw', 'transfer_out'],
            timestamp__date__gte=month_start,
            timestamp__date__lt=month_end
        ).aggregate(total=Sum('amount'))['total'] or 0

        monthly_data.append({
            'month': month_start.strftime('%b'),
            'deposits': float(deposits),
            'withdrawals': float(withdrawals),
        })

    # Transaction type distribution
    type_data = {
        'deposits': float(total_deposits),
        'withdrawals': float(total_withdrawals),
        'transfers': float(total_transfers_out),
    }

    context = {
        'account': account,
        'recent_txns': recent_txns,
        'total_deposits': total_deposits,
        'total_withdrawals': total_withdrawals,
        'total_transfers': total_transfers_out,
        'monthly_data': json.dumps(monthly_data),
        'type_data': json.dumps(type_data),
    }
    return render(request, 'banking/dashboard.html', context)


@login_required
def account_view(request):
    account = get_object_or_404(BankAccount, user=request.user)
    return render(request, 'banking/account.html', {'account': account})


@login_required
def deposit_view(request):
    account = get_object_or_404(BankAccount, user=request.user)
    if request.method == 'POST':
        form = DepositForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            description = form.cleaned_data.get('description', '')
            with db_transaction.atomic():
                account.balance += amount
                account.save()
                Transaction.objects.create(
                    account=account,
                    transaction_type='deposit',
                    amount=amount,
                    balance_after=account.balance,
                    status='completed',
                    description=description or f'Deposit of ${amount}'
                )
            messages.success(request, f'Successfully deposited ${amount:,.2f} to your account.')
            return redirect('dashboard')
    else:
        form = DepositForm()
    return render(request, 'banking/deposit.html', {'form': form, 'account': account})


@login_required
def withdraw_view(request):
    account = get_object_or_404(BankAccount, user=request.user)
    if request.method == 'POST':
        form = WithdrawForm(request.POST)
        if form.is_valid():
            amount = form.cleaned_data['amount']
            pin = form.cleaned_data['pin']
            description = form.cleaned_data.get('description', '')

            if not request.user.check_pin(pin):
                messages.error(request, 'Incorrect transaction PIN.')
                return render(request, 'banking/withdraw.html', {'form': form, 'account': account})

            if amount > account.balance:
                messages.error(request, f'Insufficient funds. Available balance: ${account.balance:,.2f}')
                return render(request, 'banking/withdraw.html', {'form': form, 'account': account})

            with db_transaction.atomic():
                account.balance -= amount
                account.save()
                Transaction.objects.create(
                    account=account,
                    transaction_type='withdraw',
                    amount=amount,
                    balance_after=account.balance,
                    status='completed',
                    description=description or f'Withdrawal of ${amount}'
                )
            messages.success(request, f'Successfully withdrew ${amount:,.2f} from your account.')
            return redirect('dashboard')
    else:
        form = WithdrawForm()
    return render(request, 'banking/withdraw.html', {'form': form, 'account': account})


@login_required
def transfer_view(request):
    account = get_object_or_404(BankAccount, user=request.user)
    if request.method == 'POST':
        form = TransferForm(request.POST)
        if form.is_valid():
            receiver_num = form.cleaned_data['receiver_account_number'].replace(' ', '')
            amount = form.cleaned_data['amount']
            pin = form.cleaned_data['pin']
            description = form.cleaned_data.get('description', '')

            if not request.user.check_pin(pin):
                messages.error(request, 'Incorrect transaction PIN.')
                return render(request, 'banking/transfer.html', {'form': form, 'account': account})

            try:
                receiver = BankAccount.objects.get(account_number=receiver_num, is_active=True)
            except BankAccount.DoesNotExist:
                messages.error(request, 'Receiver account not found.')
                return render(request, 'banking/transfer.html', {'form': form, 'account': account})

            if receiver == account:
                messages.error(request, 'Cannot transfer to your own account.')
                return render(request, 'banking/transfer.html', {'form': form, 'account': account})

            if amount > account.balance:
                messages.error(request, f'Insufficient funds. Available: ${account.balance:,.2f}')
                return render(request, 'banking/transfer.html', {'form': form, 'account': account})

            with db_transaction.atomic():
                account.balance -= amount
                account.save()
                receiver.balance += amount
                receiver.save()

                ref = Transfer.objects.create(
                    sender_account=account,
                    receiver_account=receiver,
                    amount=amount,
                    status='completed',
                    description=description
                )

                Transaction.objects.create(
                    account=account,
                    transaction_type='transfer_out',
                    amount=amount,
                    balance_after=account.balance,
                    status='completed',
                    reference_id=ref.reference_id + 'S',
                    description=f'Transfer to {receiver.account_number}',
                    related_account=receiver.account_number
                )
                Transaction.objects.create(
                    account=receiver,
                    transaction_type='transfer_in',
                    amount=amount,
                    balance_after=receiver.balance,
                    status='completed',
                    reference_id=ref.reference_id + 'R',
                    description=f'Transfer from {account.account_number}',
                    related_account=account.account_number
                )

            receiver_name = receiver.user.get_full_name() or receiver.user.username
            messages.success(request, f'Successfully transferred ${amount:,.2f} to {receiver_name}.')
            return redirect('dashboard')
    else:
        form = TransferForm()
    return render(request, 'banking/transfer.html', {'form': form, 'account': account})


@login_required
def transactions_view(request):
    account = get_object_or_404(BankAccount, user=request.user)
    txns = account.transactions.all()

    # Filters
    txn_type = request.GET.get('type', '')
    date_from = request.GET.get('from', '')
    date_to = request.GET.get('to', '')

    if txn_type:
        txns = txns.filter(transaction_type=txn_type)
    if date_from:
        txns = txns.filter(timestamp__date__gte=date_from)
    if date_to:
        txns = txns.filter(timestamp__date__lte=date_to)

    context = {
        'account': account,
        'transactions': txns,
        'txn_type': txn_type,
        'date_from': date_from,
        'date_to': date_to,
    }
    return render(request, 'banking/transactions.html', context)


@login_required
def profile_view(request):
    if request.method == 'POST':
        if 'update_profile' in request.POST:
            form = ProfileForm(request.POST, instance=request.user)
            if form.is_valid():
                form.save()
                messages.success(request, 'Profile updated successfully.')
                return redirect('profile')
        elif 'update_pin' in request.POST:
            pin_form = PinSetupForm(request.POST)
            if pin_form.is_valid():
                request.user.set_pin(pin_form.cleaned_data['pin'])
                request.user.save()
                messages.success(request, 'Transaction PIN updated successfully.')
                return redirect('profile')
    else:
        form = ProfileForm(instance=request.user)
        pin_form = PinSetupForm()
    return render(request, 'banking/profile.html', {'form': form, 'pin_form': pin_form})


@login_required
def receipt_view(request, ref_id):
    txn = get_object_or_404(Transaction, reference_id=ref_id, account__user=request.user)
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.units import inch
        import io

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
        elements = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=24, textColor=colors.HexColor('#6366f1'), spaceAfter=6)
        sub_style = ParagraphStyle('Sub', parent=styles['Normal'], fontSize=10, textColor=colors.grey)
        label_style = ParagraphStyle('Label', parent=styles['Normal'], fontSize=10, textColor=colors.grey)
        value_style = ParagraphStyle('Value', parent=styles['Normal'], fontSize=12, fontName='Helvetica-Bold')

        elements.append(Paragraph("NexusBank", title_style))
        elements.append(Paragraph("Transaction Receipt", sub_style))
        elements.append(Spacer(1, 0.3*inch))

        amount_color = colors.HexColor('#10b981') if txn.is_credit() else colors.HexColor('#ef4444')
        sign = '+' if txn.is_credit() else '-'

        data = [
            ['Reference ID', txn.reference_id],
            ['Transaction Type', txn.get_transaction_type_display()],
            ['Amount', f"{sign}${txn.amount:,.2f}"],
            ['Balance After', f"${txn.balance_after:,.2f}"],
            ['Status', txn.get_status_display()],
            ['Date & Time', txn.timestamp.strftime('%B %d, %Y at %I:%M %p UTC')],
            ['Account Number', txn.account.formatted_number()],
            ['Description', txn.description or 'N/A'],
        ]

        table = Table(data, colWidths=[2.5*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8f9fa')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#fafafa')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
            ('PADDING', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph("Thank you for banking with NexusBank", sub_style))

        doc.build(elements)
        buffer.seek(0)
        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="receipt_{ref_id}.pdf"'
        return response
    except ImportError:
        return HttpResponse("PDF generation requires reportlab.", content_type="text/plain")


@login_required
def validate_account_ajax(request):
    account_number = request.GET.get('account', '').replace(' ', '')
    try:
        acc = BankAccount.objects.get(account_number=account_number, is_active=True)
        if acc.user == request.user:
            return JsonResponse({'valid': False, 'message': 'This is your own account'})
        name = acc.user.get_full_name() or acc.user.username
        return JsonResponse({'valid': True, 'name': name})
    except BankAccount.DoesNotExist:
        return JsonResponse({'valid': False, 'message': 'Account not found'})
