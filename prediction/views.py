from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Count, Q
from .models import Department, Doctor, Patient, Appointment, AIPrediction
from .forms import DepartmentForm, DoctorForm, PatientForm,AppointmentForm, AIPredictionForm
from groq import Groq
from django.contrib.auth.decorators import login_required
import os
import time
from django.db.models import Avg 

def home(request):
    return redirect('prediction:dashboard')
@login_required
def dashboard(request):
    stats = {
        'total_departments': Department.objects.count(),
        'total_doctors': Doctor.objects.count(),
        'total_patients': Patient.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'scheduled': Appointment.objects.filter(status='SCHEDULED').count(),
        'completed': Appointment.objects.filter(status='COMPLETED').count(),
        'canceled': Appointment.objects.filter(status='CANCELED').count(),
        'avg_confidence': AIPrediction.objects.filter(status='SUCCESS').aggregate(
            avg=Avg('confidence_score'))['avg'] or 0,

        'avg_latency': AIPrediction.objects.filter(status='SUCCESS').aggregate(
            avg=Avg('latency_ms')
        )['avg'] or 0,
    }

    recent_appointments = Appointment.objects.select_related(
        'patient', 'doctor'
    ).order_by('-created_at')[:8]

    recent_predictions = AIPrediction.objects.select_related(
        'appointment__patient', 'appointment__doctor'
    ).order_by('-created_at')[:6]

    dept_stats = Department.objects.annotate(
        doctor_count=Count('doctors'),
        appointment_count=Count('doctors__appointments')
    )

    context = {
        'stats': stats,
        'recent_appointments': recent_appointments,
        'recent_predictions': recent_predictions,
        'dept_stats': dept_stats,
        'page_title': 'Dashboard',
    }
    return render(request, 'prediction/dashboard.html', context)


def department_list(request):
    departments = Department.objects.annotate(
        doctor_count=Count('doctors')
    ).order_by('name')
    return render(request, 'prediction/department_list.html', {
        'departments': departments,
        'page_title': 'Departments',
    })


def department_create(request):
    form = DepartmentForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department created successfully.')
        return redirect('prediction:department_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': 'Add Department',
        'cancel_url': 'prediction:department_list',
    })


def department_update(request, pk):
    dept = Department.objects.get(pk=pk)
    form = DepartmentForm(request.POST or None, instance=dept)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Department updated.')
        return redirect('prediction:department_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': f'Edit Department: {dept.name}',
        'cancel_url': 'prediction:department_list',
    })


def department_delete(request, pk):
    dept = Department.objects.get(pk=pk)
    if request.method == 'POST':
        dept.delete()
        messages.warning(request, 'Department deleted.')
        return redirect('prediction:department_list')
    return render(request, 'prediction/confirm_delete.html', {
        'object': dept,
        'page_title': 'Delete Department',
        'cancel_url': 'prediction:department_list',
    })



def doctor_list(request):
    q = request.GET.get('q', '')
    doctors = Doctor.objects.select_related('department').annotate(
        appt_count=Count('appointments')
    )
    if q:
        doctors = doctors.filter(
            Q(name__icontains=q) | Q(specialty__icontains=q)
        )
    return render(request, 'prediction/doctor_list.html', {
        'doctors': doctors,
        'page_title': 'Doctors',
        'q': q,
    })


def doctor_create(request):
    form = DoctorForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Doctor added successfully.')
        return redirect('prediction:doctor_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': 'Add Doctor',
        'cancel_url': 'prediction:doctor_list',
    })


def doctor_update(request, pk):
    doctor = Doctor.objects.get(pk=pk)
    form = DoctorForm(request.POST or None, instance=doctor)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Doctor updated.')
        return redirect('prediction:doctor_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': f'Edit: {doctor.name}',
        'cancel_url': 'prediction:doctor_list',
    })


def doctor_delete(request, pk):
    doctor = Doctor.objects.get(pk=pk)
    if request.method == 'POST':
        doctor.delete()
        messages.warning(request, 'Doctor removed.')
        return redirect('prediction:doctor_list')
    return render(request, 'prediction/confirm_delete.html', {
        'object': doctor,
        'page_title': 'Remove Doctor',
        'cancel_url': 'prediction:doctor_list',
    })


def patient_list(request):
    patients = Patient.objects.all()
    return render(request, 'prediction/patient_list.html', {
        'patients': patients,
        'page_title': 'Patients',
    })
def patient_create(request):
    form = PatientForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Patient registered.')
        return redirect('prediction:patient_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': 'Register Patient',
        'cancel_url': 'prediction:patient_list',
    })


def patient_update(request, pk):
    patient = Patient.objects.get(pk=pk)
    form = PatientForm(request.POST or None, instance=patient)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Patient record updated.')
        return redirect('prediction:patient_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': f'Edit: {patient.name}',
        'cancel_url': 'prediction:patient_list',
    })


def patient_delete(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        patient.delete()
        messages.warning(request, 'Patient record deleted.')
        return redirect('prediction:patient_list')
    return render(request, 'prediction/confirm_delete.html', {
        'object': patient,
        'page_title': 'Delete Patient',
        'cancel_url': 'prediction:patient_list',
    })


def appointment_list(request):
    status_filter = request.GET.get('status', '')
    appointments = Appointment.objects.select_related('patient', 'doctor')
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    return render(request, 'prediction/appointment_list.html', {
        'appointments': appointments,
        'page_title': 'Appointments',
        'status_filter': status_filter,
        'status_choices': Appointment.STATUS_CHOICES,
    })



def appointment_create(request):
    form = AppointmentForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        appointment = form.save(commit=False)
        appointment.save()
        diagnosis = "could not generate diagnosis"
        token_used = 0
        ai_status = "FAILED"
        error_msg = ""
        latency_ms = 0

        try:
            start_time = time.time()

            client = Groq(api_key=os.getenv('GROQ_API_KEY'))

            prompt = (
                "You are an experienced medical AI assistant designed to provide "
                "safe, professional, and medically cautious preliminary assessments. "
                f"A patient described their symptoms as: '{appointment.reason}'. "
                "Your task is to:\n"
                "1. Identify the most likely possible conditions based on the symptoms.\n"
                "2. Provide a short and clear preliminary assessment in 2-3 concise sentences.\n"
                "3. Mention important warning signs or emergency symptoms if relevant.\n"
                "4. Avoid making definitive diagnoses or claiming certainty.\n"
                "5. Use simple, patient-friendly language.\n"
                "6. Do not prescribe medications or treatments.\n"
                "7. Always end with a clear recommendation to consult a qualified healthcare professional.\n\n"
                
                "FORMAT YOUR RESPONSE AS CLEAN HTML using these tags only:\n"
                "- <h4> for section titles\n"
                "- <ul> and <li> for lists\n"
                "- <p> for paragraphs\n"
                "- <strong> for important warnings\n"
                "Do NOT include <html>, <body>, <head> tags or markdown. Return HTML only."
            )

            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
            )

            end_time = time.time()
            latency_ms = int((end_time - start_time) * 1000)

            diagnosis = response.choices[0].message.content
            ai_status = "SUCCESS"

            confidence_score = min(round(len(diagnosis) / 10), 95) if ai_status == "SUCCESS" else 0

            token_used = response.usage.total_tokens

        except Exception as e:
            end_time = time.time()
            latency_ms = int((end_time - start_time) * 1000)
            error_msg = str(e)
            print(error_msg)

        AIPrediction.objects.create(
            appointment=appointment,
            predicted_diagnosis=diagnosis,
            confidence_score=confidence_score,
            model_version="llama-3.1-8b-instant",
            status=ai_status,
            token_count=token_used,
            latency_ms=latency_ms,
            error_message=error_msg,
        )

        if ai_status == "SUCCESS":
            messages.success(request, 'Appointment scheduled and AI diagnosis generated.')
        else:
            messages.warning(request, 'Appointment scheduled. AI diagnosis failed — try again later.')

        return redirect('prediction:appointment_list')

    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': 'Schedule Appointment',
        'cancel_url': 'prediction:appointment_list',
    })


def appointment_update(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    form = AppointmentForm(request.POST or None, request.FILES or None, instance=appt)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Appointment updated.')
        return redirect('prediction:appointment_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': 'Edit Appointment',
        'cancel_url': 'prediction:appointment_list',
    })


def appointment_delete(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appt.delete()
        messages.warning(request, 'Appointment removed.')
        return redirect('prediction:appointment_list')
    return render(request, 'prediction/confirm_delete.html', {
        'object': appt,
        'page_title': 'Cancel Appointment',
        'cancel_url': 'prediction:appointment_list',
    })

def prediction_list(request):
    predictions = AIPrediction.objects.select_related(
        'appointment__patient', 'appointment__doctor'
    ).order_by('-created_at')
    return render(request, 'prediction/prediction_list.html', {
        'predictions': predictions,
        'page_title': 'AI Predictions',
    })


def prediction_create(request):
    form = AIPredictionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Prediction recorded.')
        return redirect('prediction:prediction_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': 'New AI Prediction',
        'cancel_url': 'prediction:prediction_list',
    })


def prediction_update(request, pk):
    pred = get_object_or_404(AIPrediction, pk=pk)
    form = AIPredictionForm(request.POST or None, instance=pred)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Prediction updated.')
        return redirect('prediction:prediction_list')
    return render(request, 'prediction/form.html', {
        'form': form,
        'page_title': 'Edit Prediction',
        'cancel_url': 'prediction:prediction_list',
    })


def prediction_delete(request, pk):
    pred = get_object_or_404(AIPrediction, pk=pk)
    if request.method == 'POST':
        pred.delete()
        messages.warning(request, 'Prediction deleted.')
        return redirect('prediction:prediction_list')
    return render(request, 'prediction/confirm_delete.html', {
        'object': pred,
        'page_title': 'Delete Prediction',
        'cancel_url': 'prediction:prediction_list',
    })
