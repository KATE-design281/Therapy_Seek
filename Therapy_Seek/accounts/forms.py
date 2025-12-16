from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User

# ---------------------------
# Registration Form
# ---------------------------
class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    user_type = forms.ChoiceField(
        choices=User.USER_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    # Optional therapist fields
    specialties = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Specialties'}),
        help_text="Comma-separated specialties (e.g., Anxiety, Depression)"
    )
    location = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Location'})
    )
    languages_spoken = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Languages Spoken'})
    )
    fees = forms.DecimalField(
        required=False,
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Fees'})
    )
    session_types = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Session Types'})
    )
    availability = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Availability'})
    )
    license_number = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'License Number'})
    )
    contact_info = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Contact Info', 'rows': 2})
    )
    insurance_accepted = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Insurance Accepted'})
    )

    class Meta:
        model = User
        fields = (
            'username', 'email', 'user_type', 'password1', 'password2',
            'specialties', 'location', 'languages_spoken', 'fees', 'session_types',
            'availability', 'license_number', 'contact_info', 'insurance_accepted'
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Update widgets
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Username'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirm Password'})


# ---------------------------
# Login Form
# ---------------------------
class UserLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'})
    )


# ---------------------------
# Profile Update Form
# ---------------------------
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            'username', 'email', 'bio', 'profile_picture', 'contact_info',
            'location', 'languages_spoken', 'specialties', 'fees', 'session_types',
            'availability', 'license_number', 'insurance_accepted'
        ]
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control'}),
            'profile_picture': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'contact_info': forms.Textarea(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'languages_spoken': forms.TextInput(attrs={'class': 'form-control'}),
            'specialties': forms.TextInput(attrs={'class': 'form-control'}),
            'fees': forms.NumberInput(attrs={'class': 'form-control'}),
            'session_types': forms.TextInput(attrs={'class': 'form-control'}),
            'availability': forms.TextInput(attrs={'class': 'form-control'}),
            'license_number': forms.TextInput(attrs={'class': 'form-control'}),
            'insurance_accepted': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Hide therapist-specific fields for clients
        if self.instance and self.instance.user_type == 'client':
            therapist_fields = [
                'specialties', 'fees', 'session_types', 'availability',
                'license_number', 'insurance_accepted'
            ]
            for field in therapist_fields:
                self.fields[field].widget = forms.HiddenInput()
