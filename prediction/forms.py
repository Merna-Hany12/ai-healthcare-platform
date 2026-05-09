from django import forms
from .models import Department, Doctor, Patient, Appointment, AIPrediction
from django.core.exceptions import ValidationError


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Department name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Brief description...'
            }),
        }


class DoctorForm(forms.ModelForm):
    class Meta:
        model = Doctor
        fields = ['name', 'specialty', 'email', 'department']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Full name'
            }),
            'specialty': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Cardiology'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'doctor@hospital.com'
            }),
            'department': forms.Select(attrs={
                'class': 'form-select'
            }),
        }


class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'date_of_birth', 'phone']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Patient full name'
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+1 (555) 000-0000'
            }),
        }


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'date_time', 'reason', 'status', 'medical_document']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'date_time': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Reason for visit...'
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_reason(self):
        reason = self.cleaned_data.get('reason', '')
        if len(reason) < 10:
            raise ValidationError("Reason must be at least 10 characters long.")
        return reason
    
class AIPredictionForm(forms.ModelForm):
    class Meta:
        model = AIPrediction
        fields = [
            'appointment', 'predicted_diagnosis', 'confidence_score',
            'model_version', 'status', 'error_message', 'latency_ms'
        ]
        widgets = {
            'appointment': forms.Select(attrs={'class': 'form-select'}),
            'predicted_diagnosis': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. Hypertension'
            }),
            'confidence_score': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'max': '1',
                'placeholder': '0.00 – 1.00'
            }),
            'model_version': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. v2.1.0'
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'error_message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Optional error details...'
            }),
            'latency_ms': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'ms'
            }),
        }
