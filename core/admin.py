"""
RLES Admin Configuration
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Faculty, Student, Lab, LabQuestion, StudentExperiment, Marks


# ---------------------------------------------------------------------------
# Faculty Admin
# ---------------------------------------------------------------------------
@admin.register(Faculty)
class FacultyAdmin(UserAdmin):
    model = Faculty
    list_display = ('subject_name', 'faculty_name', 'semester_year', 'branch', 'is_staff')
    list_filter = ('semester_year', 'branch', 'is_staff')
    search_fields = ('subject_name', 'faculty_name')
    ordering = ('subject_name',)

    fieldsets = (
        (None, {'fields': ('subject_name', 'password')}),
        ('Personal Info', {'fields': ('faculty_name', 'semester_year', 'branch')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important Dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('subject_name', 'faculty_name', 'semester_year', 'branch', 'password1', 'password2'),
        }),
    )


# ---------------------------------------------------------------------------
# Student Admin
# ---------------------------------------------------------------------------
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('roll_no', 'name', 'semester_year', 'branch', 'subject')
    list_filter = ('semester_year', 'branch', 'subject')
    search_fields = ('roll_no', 'name')


# ---------------------------------------------------------------------------
# Lab & LabQuestion Admin
# ---------------------------------------------------------------------------
class LabQuestionInline(admin.TabularInline):
    model = LabQuestion
    extra = 1


@admin.register(Lab)
class LabAdmin(admin.ModelAdmin):
    list_display = ('lab_name', 'date_of_conduct', 'created_by')
    list_filter = ('date_of_conduct',)
    inlines = [LabQuestionInline]


# ---------------------------------------------------------------------------
# StudentExperiment Admin
# ---------------------------------------------------------------------------
@admin.register(StudentExperiment)
class StudentExperimentAdmin(admin.ModelAdmin):
    list_display = ('student', 'lab', 'assigned_question', 'assigned_date')
    list_filter = ('lab',)


# ---------------------------------------------------------------------------
# Marks Admin
# ---------------------------------------------------------------------------
@admin.register(Marks)
class MarksAdmin(admin.ModelAdmin):
    list_display = ('student', 'lab', 'writeup_marks', 'execution_marks', 'viva_marks', 'total_marks', 'faculty')
    list_filter = ('lab', 'faculty')
    search_fields = ('student__name', 'student__roll_no')
