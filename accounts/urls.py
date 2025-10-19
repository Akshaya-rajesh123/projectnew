from django.urls import path, include
from . import views
urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('my_profile/', views.my_profile, name='my_profile'),

    path('admin_dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('patient_dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('doctor_dashboard/', views.doctor_dashboard, name='doctor_dashboard'),

    path('book_appointment/', views.book_appointment, name='book_appointment'),
    path('my_prescriptions/', views.my_prescriptions, name='my_prescriptions'),
    path('doctor_appointments/', views.doctor_appointments, name='doctor_appointments'),
    path('health_tips/', views.health_tips, name='health_tips'),

    path('doctor/prescribe/', views.prescribe_view, name='doctor_prescribe'),
    path('prescribe/<int:appointment_id>/', views.prescribe_view, name='prescribe_view'),

    path('order-medicines/<int:prescription_id>/', views.order_medicines, name='order_medicines'),


    path('nlp/', include('nlp_engine.urls')),
]
