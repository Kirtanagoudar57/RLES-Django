"""
Custom authentication backend — authenticate by subject_name + semester_year.
"""
from django.contrib.auth.backends import BaseBackend
from .models import Faculty


class SubjectAuthBackend(BaseBackend):
    """Authenticate faculty using subject_name, semester_year, and password."""

    def authenticate(self, request, subject_name=None, semester_year=None, password=None, **kwargs):
        try:
            faculty = Faculty.objects.get(
                subject_name=subject_name,
                semester_year=semester_year,
            )
        except Faculty.DoesNotExist:
            return None

        if faculty.check_password(password):
            return faculty
        return None

    def get_user(self, user_id):
        try:
            return Faculty.objects.get(pk=user_id)
        except Faculty.DoesNotExist:
            return None
