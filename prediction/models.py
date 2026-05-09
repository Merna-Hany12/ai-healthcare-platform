from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

# Create your models here.
class Department(models.Model):
    name=models.CharField(unique=True,max_length=20)
    description=models.TextField()
    def __str__(self):
        return self.name
    
class Doctor(models.Model):
    name = models.CharField(max_length=255)
    specialty = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    department = models.ForeignKey( Department,
        on_delete=models.CASCADE,
        related_name='doctors'
    )
    def __str__(self):
        return f"{self.name} ({self.specialty})"

class Patient(models.Model):
    name = models.CharField(max_length=255)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=20)

    def __str__(self):
        return self.name
    
class Appointment(models.Model):

    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('COMPLETED', 'Completed'),
        ('CANCELED', 'Canceled'),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    date_time = models.DateTimeField()
    reason = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SCHEDULED'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    medical_document = models.ImageField(
        upload_to='records/',
        blank=True,
        null=True
    )
    class Meta:
        ordering = ['-date_time']

        indexes = [
            models.Index(fields=['date_time']),
            models.Index(fields=['status']),
        ]

        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'date_time'],
                name='unique_doctor_appointment_time'
            )
        ]

    def __str__(self):
        return f"{self.patient.name} → {self.doctor.name} [{self.status}]"


class AIPrediction(models.Model):

    STATUS_CHOICES = [
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]

    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.CASCADE,
        related_name='ai_predictions'
    )

    predicted_diagnosis = models.CharField(max_length=255)
    confidence_score = models.FloatField(
        validators=[
            MinValueValidator(0.0),
            MaxValueValidator(1.0)
        ]
    )
    model_version = models.CharField(max_length=100)

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='SUCCESS'
    )
    error_message = models.TextField(blank=True, null=True)
    latency_ms = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    token_count = models.IntegerField(default=0)
    def __str__(self):
        return f"{self.appointment} → {self.predicted_diagnosis} ({self.status})"