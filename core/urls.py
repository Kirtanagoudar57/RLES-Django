"""
RLES URL Configuration
"""
from django.urls import path
from . import views

urlpatterns = [
    # Root
    path('', views.root_redirect, name='root'),

    # Auth
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Students
    path('students/', views.student_list_view, name='student_list'),
    path('students/add/', views.student_add_view, name='student_add'),
    path('students/<int:student_id>/', views.student_detail_view, name='student_detail'),

    # Labs
    path('labs/', views.lab_list_view, name='lab_list'),
    path('labs/add/', views.lab_add_view, name='lab_add'),
    path('labs/<int:lab_id>/', views.lab_detail_view, name='lab_detail'),
    path('labs/<int:lab_id>/edit/', views.lab_edit_view, name='lab_edit'),
    path('labs/<int:lab_id>/delete/', views.lab_delete_view, name='lab_delete'),

    # Experiment Assigning
    path('experiments/assign/', views.experiment_assign_view, name='experiment_assign'),

    # Marks
    path('marks/', views.marks_list_view, name='marks_list'),
    path('marks/export/', views.marks_export_csv, name='marks_export'),
    path('marks/all/', views.all_students_marks_view, name='all_students_marks'),
]
