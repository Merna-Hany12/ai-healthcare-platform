from django.contrib import admin
from .models import Department, Doctor, Patient, Appointment, AIPrediction

# Register your models here.

admin.site.register(Department)
admin.site.register(Doctor)
admin.site.register(Patient)
@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display= ('patient', 'doctor', 'date_time', 'status', 'medical_document')
    list_filter= ('status', 'doctor', 'date_time')
    search_fields = ('patient__name', 'doctor__name', 'reason')
    ordering= ('-date_time',)
 
@admin.register(AIPrediction)
class AIPredictionAdmin(admin.ModelAdmin):
    list_display= ('appointment', 'predicted_diagnosis', 'confidence_score', 'model_version', 'status')
    list_filter= ('status', 'model_version')
    search_fields = ('predicted_diagnosis', 'appointment__patient__name')
    ordering= ('-id',)