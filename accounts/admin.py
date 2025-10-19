from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from . models import *

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'phone', 'department')
    search_fields = ('full_name', 'email', 'department')
    list_filter = ('department',)
admin.site.register(Patient)
admin.site.register(Login)
admin.site.register(Schedule)
