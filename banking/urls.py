from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('account/', views.account_view, name='account'),
    path('deposit/', views.deposit_view, name='deposit'),
    path('withdraw/', views.withdraw_view, name='withdraw'),
    path('transfer/', views.transfer_view, name='transfer'),
    path('transactions/', views.transactions_view, name='transactions'),
    path('profile/', views.profile_view, name='profile'),
    path('receipt/<str:ref_id>/', views.receipt_view, name='receipt'),
    path('ajax/validate-account/', views.validate_account_ajax, name='validate_account'),
]
