from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import PasswordResetView, PasswordResetConfirmView 
from django.urls import reverse_lazy
from .forms import UserRegistrationForm, UserLoginForm, UserProfileForm

# ------------------------------
# Registration View
# ------------------------------
def register_view(request):
    if request.user.is_authenticated:
        return redirect('media_assets:dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            # Save user but don't commit yet if we want extra fields
            user = form.save(commit=False)

            # Therapist-specific fields
            if user.user_type == 'therapist':
                user.specialties = form.cleaned_data.get('specialties')
                user.location = form.cleaned_data.get('location')
                user.languages_spoken = form.cleaned_data.get('languages_spoken')
                user.fees = form.cleaned_data.get('fees')
                user.session_types = form.cleaned_data.get('session_types')
                user.availability = form.cleaned_data.get('availability')
                user.license_number = form.cleaned_data.get('license_number')
                user.contact_info = form.cleaned_data.get('contact_info')
                user.insurance_accepted = form.cleaned_data.get('insurance_accepted')

            # Save user to database
            user.save()

            # Log in the new user
            login(request, user)
            messages.success(request, f'Welcome {user.username}! Your account has been successfully created.')
            return redirect('media_assets:dashboard')
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form}) 

# ------------------------------
# Login View
# ------------------------------
def login_view(request):
    if request.user.is_authenticated:
        return redirect('media_assets:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back {user.username}!')
                return redirect('media_assets:dashboard')
    else:
        form = UserLoginForm()
        
    return render(request, 'accounts/login.html', {'form': form}) 

# ------------------------------
# Logout View
# ------------------------------
@login_required
def logout_view(request):
    logout(request)
    messages.info(request, f"You have logged out successfully!!")
    return redirect('accounts:login')

# ------------------------------
# Profile View
# ------------------------------
@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})

# ------------------------------
# Password Reset Views
# ------------------------------
class CustomPasswordResetView(PasswordResetView):
    template_name = 'accounts/password_reset.html'
    email_template_name = 'accounts/password_reset_email.html'
    success_url = reverse_lazy('accounts:password_reset_done')

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset_confirm.html'
    success_url = reverse_lazy('accounts:password_reset_complete')
