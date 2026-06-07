"""
RLES Models
"""
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone


# ---------------------------------------------------------------------------
# Custom User Manager
# ---------------------------------------------------------------------------
class FacultyManager(BaseUserManager):
    """Custom manager for Faculty (custom user model)."""

    def create_user(self, subject_name, password=None, **extra_fields):
        if not subject_name:
            raise ValueError('Subject name is required')
        user = self.model(subject_name=subject_name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, subject_name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('faculty_name', 'Admin')
        extra_fields.setdefault('semester_year', 'admin')
        extra_fields.setdefault('branch', 'admin')
        return self.create_user(subject_name, password, **extra_fields)


# ---------------------------------------------------------------------------
# Faculty (Custom User)
# ---------------------------------------------------------------------------
class Faculty(AbstractUser):
    """Faculty member — acts as the auth user."""

    # Remove default username field; use subject_name instead
    username = None

    faculty_name = models.CharField(max_length=150)
    subject_name = models.CharField(max_length=150, unique=True)
    semester_year = models.CharField(max_length=20)
    branch = models.CharField(max_length=100)

    USERNAME_FIELD = 'subject_name'
    REQUIRED_FIELDS = []  # subject_name + password are handled automatically

    objects = FacultyManager()

    class Meta:
        verbose_name = 'Faculty'
        verbose_name_plural = 'Faculty'

    def __str__(self):
        return f"{self.faculty_name} ({self.subject_name})"


# ---------------------------------------------------------------------------
# Student
# ---------------------------------------------------------------------------
class Student(models.Model):
    """Student — shared globally across matching faculty."""

    name = models.CharField(max_length=150)
    roll_no = models.CharField(max_length=30, unique=True)
    semester_year = models.CharField(max_length=20)
    branch = models.CharField(max_length=100)
    subject = models.CharField(max_length=150)
    created_by = models.ForeignKey(
        Faculty,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_students',
    )

    class Meta:
        ordering = ['roll_no']

    def __str__(self):
        return f"{self.roll_no} — {self.name}"


# ---------------------------------------------------------------------------
# Lab
# ---------------------------------------------------------------------------
class Lab(models.Model):
    """A lab session created by a faculty."""

    lab_name = models.CharField(max_length=200)
    date_of_conduct = models.DateField()
    assigned = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        Faculty,
        on_delete=models.CASCADE,
        related_name='labs',
    )

    class Meta:
        ordering = ['-date_of_conduct']

    def __str__(self):
        return self.lab_name


# ---------------------------------------------------------------------------
# Lab Question
# ---------------------------------------------------------------------------
class LabQuestion(models.Model):
    """Individual question within a lab."""

    lab = models.ForeignKey(
        Lab,
        on_delete=models.CASCADE,
        related_name='questions',
    )
    question_number = models.PositiveIntegerField()
    question_text = models.TextField()

    class Meta:
        ordering = ['question_number']
        unique_together = ('lab', 'question_number')

    def __str__(self):
        return f"Q{self.question_number}: {self.question_text[:50]}"


# ---------------------------------------------------------------------------
# Student Experiment
# ---------------------------------------------------------------------------
class StudentExperiment(models.Model):
    """Tracks which question was assigned to which student for a lab."""

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='experiments',
    )
    lab = models.ForeignKey(
        Lab,
        on_delete=models.CASCADE,
        related_name='experiments',
    )
    assigned_question = models.ForeignKey(
        LabQuestion,
        on_delete=models.CASCADE,
        related_name='assignments',
    )
    assigned_date = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ('student', 'lab')  # prevent duplicate assignment
        ordering = ['student__roll_no']

    def __str__(self):
        return f"{self.student.roll_no} → {self.lab.lab_name} → Q{self.assigned_question.question_number}"


# ---------------------------------------------------------------------------
# Marks
# ---------------------------------------------------------------------------
class Marks(models.Model):
    """Marks awarded to a student for a lab."""

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name='marks',
    )
    lab = models.ForeignKey(
        Lab,
        on_delete=models.CASCADE,
        related_name='marks',
    )
    writeup_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    execution_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    viva_marks = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    total_marks = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    faculty = models.ForeignKey(
        Faculty,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='given_marks',
    )
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Marks'
        verbose_name_plural = 'Marks'
        unique_together = ('student', 'lab')
        ordering = ['student__roll_no', 'lab__lab_name']

    def save(self, *args, **kwargs):
        self.total_marks = self.writeup_marks + self.execution_marks + self.viva_marks
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.roll_no} — {self.lab.lab_name}: {self.total_marks}"
