from django.db import models
from django.db import models

class Login(models.Model):
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)
    user_type = models.CharField(max_length=20)  # 'PATIENT' or 'DOCTOR'

    def __str__(self):
        return self.username


class Patient(models.Model):
    LOGIN = models.ForeignKey(Login, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    dob = models.DateField()
    address = models.TextField()
    gender = models.CharField(max_length=10)

    def __str__(self):
        return self.full_name


class Doctor(models.Model):
    LOGIN = models.ForeignKey(Login, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    dob = models.DateField()
    address = models.TextField()
    gender = models.CharField(max_length=10)
    department = models.CharField(max_length=100,default='General')

    def __str__(self):
           return f"{self.full_name} - {self.department}"



class Staff(models.Model):
    LOGIN=models.ForeignKey(Login,on_delete=models.CASCADE)
    staffname=models.CharField(max_length=100)
    department=models.CharField(max_length=100)
    phone=models.CharField(max_length=100)

    def __str__(self):
        return self.staffname
    

    
class Schedule(models.Model):
    DOCTOR=models.ForeignKey(Doctor,on_delete=models.CASCADE)
    date=models.CharField(max_length=100)
    fromtime=models.CharField(max_length=100)
    totime=models.CharField(max_length=100)
    slotes=models.CharField(max_length=1000)

    def __str__(self):
        return self.date

class Appointment(models.Model):
    DOCTOR=models.ForeignKey(Doctor,on_delete=models.CASCADE)
    PATIENTNAME=models.ForeignKey(Patient,on_delete=models.CASCADE)
    date=models.DateField()
    time= models.CharField(max_length=20,default='PENDING')
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    def __str__(self):
      return f"{self.PATIENTNAME.full_name} - {self.date} - {self.status}"

class MedicineOrder(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    prescription_file = models.FileField(upload_to='prescriptions/', blank=True, null=True)
    prescription_text = models.TextField(blank=True, null=True)
    order_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='PENDING')  # PENDING / APPROVED / REJECTED / DELIVERED

    def __str__(self):
        return f"Order #{self.id} - {self.patient.full_name}"
from django.db import models

class Prescription(models.Model):
    doctor = models.ForeignKey('Doctor', on_delete=models.CASCADE)
    patient = models.ForeignKey('Patient', on_delete=models.CASCADE)
    appointment = models.ForeignKey('Appointment', on_delete=models.CASCADE, null=True, blank=True)
    content = models.TextField()  # the prescription text
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prescription for {self.patient.full_name} by {self.doctor.full_name}"
#view prescription from from doctor and order
class MedicineOrder(models.Model):
    prescription = models.ForeignKey('Prescription', on_delete=models.CASCADE)
    patient = models.ForeignKey('Patient', on_delete=models.CASCADE)
    doctor = models.ForeignKey('Doctor', on_delete=models.CASCADE)
    address = models.TextField(default='Not provided')
    status = models.CharField(max_length=20, default='PENDING')  # PENDING / APPROVED / DELIVERED
    ordered_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order for {self.patient.full_name} ({self.status})"



