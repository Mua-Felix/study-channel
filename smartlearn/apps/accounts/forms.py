from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser


class RegisterForm(UserCreationForm):
    """
    Public registration form.
    Role is FIXED to 'student' — no role selection exposed to public.
    Lecturers and parents are created by admin only.
    """
    email = forms.EmailField(required=True, help_text="Required.")
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    phone = forms.CharField(
        max_length=9, required=False,
        help_text="9-digit Cameroonian number (MTN/Orange MoMo)"
    )

    class Meta:
        model = CustomUser
        # NOTE: 'role' intentionally excluded — always defaults to 'student'
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'phone', 'password1', 'password2'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = 'student'           # always student from public registration
        user.is_verified = False        # must wait for admin approval
        user.is_active = True           # can login, but hits verification gate
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone', 'bio', 'date_of_birth', 'profile_picture']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


class AdminCreateUserForm(UserCreationForm):
    """
    Used by admin to create lecturer / parent accounts with a specific role.
    Only accessible from the admin approval panel — never shown publicly.
    """
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'first_name', 'last_name', 'phone', 'role', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Admin can assign any role
        self.fields['role'].choices = [
            ('student', '🎓 Student'),
            ('lecturer', '👨‍🏫 Lecturer'),
            ('parent', '👪 Parent'),
        ]
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.is_verified = True   # admin-created accounts are pre-verified
        user.is_active = True
        if commit:
            user.save()
        return user
