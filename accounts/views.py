from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages
from django.utils.timezone import localdate
from .models import Login, MedicineOrder, Patient, Doctor, Prescription, Appointment

# 🏠 Home Page
def home(request):
    return render(request, 'home.html')


# 📝 SIGNUP VIEW
def signup(request):
    if request.method == 'POST':
        full_name = request.POST['full_name']
        email = request.POST['email']
        phone = request.POST['phone']
        dob = request.POST['dob']
        address = request.POST['address']
        gender = request.POST['gender']
        role = 'PATIENT'
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('signup')

        if Login.objects.filter(username=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('signup')

        login_obj = Login.objects.create(username=email, password=password1, user_type=role)

        Patient.objects.create(
            LOGIN=login_obj,
            full_name=full_name,
            email=email,
            phone=phone,
            dob=dob,
            address=address,
            gender=gender
        )

        messages.success(request, "Account created successfully! Please login.")
        return redirect('login')

    return render(request, 'accounts/signup.html')


# 🔐 LOGIN VIEW
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if Login.objects.filter(username=username, password=password).exists():
            user = Login.objects.get(username=username, password=password)
            request.session['lid'] = user.pk

            if user.user_type.upper() == "ADMIN":
                messages.success(request, "Welcome Admin 👑")
                return redirect('admin_dashboard')
            elif user.user_type == "DOCTOR":
                messages.success(request, "Welcome Doctor 🩺")
                return redirect('doctor_dashboard')
            elif user.user_type == "PATIENT":
                messages.success(request, "Welcome Patient 😊")
                return redirect('patient_dashboard')
            else:
                messages.error(request, "Invalid user type.")
                return redirect('login')
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login')
    return render(request, 'login.html')


# 🧍 Helper to get Patient from session
def _require_patient(request):
    lid = request.session.get("lid")
    if not lid:
        return None
    try:
        return Patient.objects.get(LOGIN_id=lid)
    except Patient.DoesNotExist:
        return None


# 📅 Book Appointment
def book_appointment(request):
    patient_id = request.session.get('lid')
    patient = Patient.objects.get(LOGIN_id=patient_id)
    doctors = Doctor.objects.all()

    if request.method == 'POST':
        doctor_id = request.POST.get('doctor_id')
        date = request.POST.get('date')
        time = request.POST.get('time')

        doctor = get_object_or_404(Doctor, id=doctor_id)
        Appointment.objects.create(
            DOCTOR=doctor,
            PATIENTNAME=patient,
            date=date,
            time=time,
            status='PENDING'
        )

        messages.success(request, "Appointment booked successfully ✅")
        return redirect('patient_dashboard')

    return render(request, 'patients/book_appointment.html', {'doctors': doctors})


# 🧠 Health Tips Page
def health_tips(request):
    tips = [
        {"title": "Hydration matters", "body": "Aim for 6–8 glasses of water daily."},
        {"title": "Move every hour", "body": "A quick 2-minute walk keeps energy up."},
        {"title": "Sleep routine", "body": "Go to bed and wake up at consistent times."},
    ]
    return render(request, 'patients/health_tips.html', {"tips": tips})


# 🧾 My Prescriptions (Patient)
def my_prescriptions(request):
    patient_id = request.session.get('lid')
    patient = get_object_or_404(Patient, LOGIN_id=patient_id)
    prescriptions = Prescription.objects.filter(patient=patient).order_by('-created_at')
    return render(request, 'patients/my_prescriptions.html', {'prescriptions': prescriptions})


# 🏥 Doctor: View Appointments
def doctor_appointments(request):
    doctor_id = request.session.get('lid')
    doctor = get_object_or_404(Doctor, LOGIN_id=doctor_id)
    appointments = Appointment.objects.filter(DOCTOR=doctor)

    if request.method == 'POST':
        appointment_id = request.POST.get('appointment_id')
        action = request.POST.get('action')
        appointment = get_object_or_404(Appointment, id=appointment_id, DOCTOR=doctor)
        if action == 'accept':
            appointment.status = 'ACCEPTED'
        elif action == 'reject':
            appointment.status = 'REJECTED'
        appointment.save()
        return redirect('doctor_appointments')

    return render(request, 'doctor/appointments.html', {
        'appointments': appointments,
        'doctor': doctor
    })


# 🩺 Doctor — Prescription Writing
def prescribe_view(request,appointment_id):
    doctor_id = request.session.get('lid')
    doctor = get_object_or_404(Doctor, LOGIN_id=doctor_id)
    appointments = Appointment.objects.filter(DOCTOR=doctor, status='ACCEPTED')

    if request.method == 'POST':
        appointment_id = request.POST.get('appointment_id')
        content = request.POST.get('content')

        appointment = get_object_or_404(Appointment, id=appointment_id, DOCTOR=doctor, status='ACCEPTED')
        patient = appointment.PATIENTNAME

        Prescription.objects.create(
            doctor=doctor,
            patient=patient,
            appointment=appointment,
            content=content
        )

        messages.success(request, f"Prescription for {patient.full_name} saved successfully ✅")
        return redirect('doctor_dashboard')
        context = {
            'appointment_id': appointment_id,
        }
    return render(request, 'doctor/prescribe.html', {
        'appointments': appointments
    })


# 💊 Patient — Order Medicines
def order_medicines(request, prescription_id):
    patient_id = request.session.get('lid')
    patient = get_object_or_404(Patient, LOGIN_id=patient_id)
    prescription = get_object_or_404(Prescription, id=prescription_id, patient=patient)

    if request.method == 'POST':
        address = request.POST.get('address')
        MedicineOrder.objects.create(
            prescription=prescription,
            patient=patient,
            doctor=prescription.doctor,
            address=address,
            status='PENDING'
        )
        messages.success(request, "Your medicine order has been placed ✅")
        return redirect('my_prescriptions')

    return render(request, 'patients/order_medicine.html', {'prescription': prescription})
def my_profile(request):
    patient = _require_patient(request)
    if not patient:
        return redirect("login")

    if request.method == "POST":
        patient.full_name = request.POST.get("full_name", patient.full_name)
        patient.email = request.POST.get("email", patient.email)
        patient.phone = request.POST.get("phone", patient.phone)
        patient.dob = request.POST.get("dob", patient.dob)
        patient.address = request.POST.get("address", patient.address)
        patient.save()
        messages.success(request, "Profile updated ✨")
        return redirect("my_profile")

    return render(request, "patients/profile.html", {"patient": patient})


# 🧭 Dashboards
def admin_dashboard(request):
    return render(request, 'dashboards/admin_dashboard.html')


def doctor_dashboard(request):
    doctor = Doctor.objects.get(LOGIN_id=request.session['lid'])
    appointments = Appointment.objects.filter(DOCTOR=doctor).order_by('date', 'time')
    return render(request, 'dashboards/doctor_dashboard.html', {'appointments': appointments})


def patient_dashboard(request):
    return render(request, 'dashboards/patient_dashboard.html')


# 🚪 Logout
def logout_view(request):
    request.session.flush()
    return redirect('login')
