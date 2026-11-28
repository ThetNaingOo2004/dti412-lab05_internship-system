from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['username', 'email', 'student_id', 'faculty', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Academic Info', {'fields': ('student_id', 'faculty')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)