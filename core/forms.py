"""
RLES Forms
"""
from django import forms
from .models import Faculty, Student, Lab


# ---------------------------------------------------------------------------
# Signup Form
# ---------------------------------------------------------------------------
class SignupForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a password',
        }),
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm password',
        }),
    )

    class Meta:
        model = Faculty
        fields = ['faculty_name', 'subject_name', 'semester_year', 'branch']
        widgets = {
            'faculty_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Dr. Sharma',
            }),
            'subject_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Data Structures',
            }),
            'semester_year': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. sem05-2026',
            }),
            'branch': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. CSE',
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm = cleaned_data.get('confirm_password')
        if password and confirm and password != confirm:
            raise forms.ValidationError('Passwords do not match.')
        return cleaned_data


# ---------------------------------------------------------------------------
# Login Form
# ---------------------------------------------------------------------------
class LoginForm(forms.Form):
    subject_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Subject Name',
        }),
    )
    semester_year = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. sem05-2026',
        }),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
        }),
    )


# ---------------------------------------------------------------------------
# Student Form
# ---------------------------------------------------------------------------
class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'roll_no', 'semester_year', 'branch', 'subject']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Student Name',
            }),
            'roll_no': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Roll Number',
            }),
            'semester_year': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. sem05-2026',
            }),
            'branch': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. CSE',
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Data Structures',
            }),
        }


# ---------------------------------------------------------------------------
# Lab Form
# ---------------------------------------------------------------------------
class LabForm(forms.ModelForm):
    class Meta:
        model = Lab
        fields = ['lab_name', 'date_of_conduct']
        widgets = {
            'lab_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Lab Name',
            }),
            'date_of_conduct': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
        }
