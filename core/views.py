"""
RLES Views
"""
import csv
import random
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Avg, Max, Min, Count, Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import SignupForm, LoginForm, StudentForm, LabForm
from .models import Faculty, Student, Lab, LabQuestion, StudentExperiment, Marks


# ═══════════════════════════════════════════════════════════════════════════
# AUTH VIEWS
# ═══════════════════════════════════════════════════════════════════════════

def signup_view(request):
    """Faculty registration."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            faculty = Faculty.objects.create_user(
                subject_name=form.cleaned_data['subject_name'],
                password=form.cleaned_data['password'],
                faculty_name=form.cleaned_data['faculty_name'],
                semester_year=form.cleaned_data['semester_year'],
                branch=form.cleaned_data['branch'],
            )
            messages.success(request, 'Account created successfully! Please login.')
            return redirect('login')
    else:
        form = SignupForm()

    return render(request, 'core/signup.html', {'form': form})


def login_view(request):
    """Faculty login."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                subject_name=form.cleaned_data['subject_name'],
                semester_year=form.cleaned_data['semester_year'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.faculty_name}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid credentials. Please try again.')
    else:
        form = LoginForm()

    return render(request, 'core/login.html', {'form': form})


def logout_view(request):
    """Logout and redirect to login page."""
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


# ═══════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════

@login_required
def dashboard_view(request):
    """Dashboard with analytics cards."""
    faculty = request.user

    # Students matching this faculty's semester/branch/subject
    students = Student.objects.filter(
        semester_year=faculty.semester_year,
        branch=faculty.branch,
        subject=faculty.subject_name,
    )
    total_students = students.count()

    # Labs created by this faculty
    total_labs = Lab.objects.filter(created_by=faculty).count()

    # Experiments assigned (for this faculty's labs)
    labs = Lab.objects.filter(created_by=faculty)
    total_experiments = StudentExperiment.objects.filter(lab__in=labs).count()

    # Average marks for this faculty's labs
    avg_marks = Marks.objects.filter(lab__in=labs).aggregate(
        avg=Avg('total_marks')
    )['avg'] or 0

    context = {
        'total_students': total_students,
        'total_labs': total_labs,
        'total_experiments': total_experiments,
        'avg_marks': round(avg_marks, 2),
    }
    return render(request, 'core/dashboard.html', context)


# ═══════════════════════════════════════════════════════════════════════════
# MODULE 1: STUDENTS DATA
# ═══════════════════════════════════════════════════════════════════════════

@login_required
def student_list_view(request):
    """List students matching faculty's semester/branch/subject."""
    faculty = request.user
    students = Student.objects.filter(
        semester_year=faculty.semester_year,
        branch=faculty.branch,
        subject=faculty.subject_name,
    )

    # Search
    query = request.GET.get('q', '')
    if query:
        students = students.filter(
            Q(name__icontains=query) | Q(roll_no__icontains=query)
        )

    paginator = Paginator(students, 25)
    page = request.GET.get('page')
    students_page = paginator.get_page(page)

    context = {
        'students': students_page,
        'query': query,
    }
    return render(request, 'core/students/list.html', context)


@login_required
def student_add_view(request):
    """Add a new student."""
    faculty = request.user

    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save(commit=False)
            student.created_by = faculty
            student.save()
            messages.success(request, f'Student "{student.name}" added successfully!')
            return redirect('student_list')
    else:
        # Pre-fill with faculty's values
        form = StudentForm(initial={
            'semester_year': faculty.semester_year,
            'branch': faculty.branch,
            'subject': faculty.subject_name,
        })

    return render(request, 'core/students/add.html', {'form': form})


@login_required
def student_detail_view(request, student_id):
    """Student detail — view assigned labs and enter/edit marks."""
    faculty = request.user
    student = get_object_or_404(Student, id=student_id)

    # Get all experiments assigned to this student for this faculty's labs
    faculty_labs = Lab.objects.filter(created_by=faculty)
    experiments = StudentExperiment.objects.filter(
        student=student,
        lab__in=faculty_labs,
    ).select_related('lab', 'assigned_question')

    # Build data for template: each experiment with its marks (if any)
    experiment_data = []
    for exp in experiments:
        marks_obj = Marks.objects.filter(student=student, lab=exp.lab).first()
        experiment_data.append({
            'experiment': exp,
            'marks': marks_obj,
        })

    if request.method == 'POST':
        # Save / update marks for a specific lab
        lab_id = request.POST.get('lab_id')
        lab = get_object_or_404(Lab, id=lab_id, created_by=faculty)

        writeup = Decimal(request.POST.get('writeup_marks', '0') or '0')
        execution = Decimal(request.POST.get('execution_marks', '0') or '0')
        viva = Decimal(request.POST.get('viva_marks', '0') or '0')

        marks_obj, created = Marks.objects.update_or_create(
            student=student,
            lab=lab,
            defaults={
                'writeup_marks': writeup,
                'execution_marks': execution,
                'viva_marks': viva,
                'faculty': faculty,
            },
        )
        messages.success(request, f'Marks {"saved" if created else "updated"} for {student.name} — {lab.lab_name}!')
        return redirect('student_detail', student_id=student.id)

    context = {
        'student': student,
        'experiment_data': experiment_data,
    }
    return render(request, 'core/students/detail.html', context)


# ═══════════════════════════════════════════════════════════════════════════
# MODULE 2: ALL LABS
# ═══════════════════════════════════════════════════════════════════════════

@login_required
def lab_list_view(request):
    """List all labs created by the logged-in faculty."""
    faculty = request.user
    labs = Lab.objects.filter(created_by=faculty).annotate(
        question_count=Count('questions')
    )

    context = {'labs': labs}
    return render(request, 'core/labs/list.html', context)


@login_required
def lab_add_view(request):
    """Create a new lab with questions."""
    faculty = request.user

    if request.method == 'POST':
        form = LabForm(request.POST)
        if form.is_valid():
            lab = form.save(commit=False)
            lab.created_by = faculty
            lab.save()

            # Process dynamic questions
            question_texts = request.POST.getlist('question_text')
            for i, text in enumerate(question_texts, start=1):
                text = text.strip()
                if text:
                    LabQuestion.objects.create(
                        lab=lab,
                        question_number=i,
                        question_text=text,
                    )

            messages.success(request, f'Lab "{lab.lab_name}" created with {len(question_texts)} question(s)!')
            return redirect('lab_list')
    else:
        form = LabForm()

    return render(request, 'core/labs/add.html', {'form': form})


@login_required
def lab_detail_view(request, lab_id):
    """View lab information and its questions."""
    lab = get_object_or_404(Lab, id=lab_id, created_by=request.user)
    questions = lab.questions.all()

    context = {
        'lab': lab,
        'questions': questions,
    }
    return render(request, 'core/labs/detail.html', context)


@login_required
def lab_edit_view(request, lab_id):
    """Edit lab if not assigned."""
    lab = get_object_or_404(Lab, id=lab_id, created_by=request.user)

    if lab.assigned:
        messages.error(request, 'This lab has already been assigned and cannot be edited.')
        return redirect('lab_list')

    if request.method == 'POST':
        form = LabForm(request.POST, instance=lab)
        if form.is_valid():
            form.save()

            # Process dynamic questions
            # First, clear existing questions to replace them
            lab.questions.all().delete()
            
            question_texts = request.POST.getlist('question_text')
            for i, text in enumerate(question_texts, start=1):
                text = text.strip()
                if text:
                    LabQuestion.objects.create(
                        lab=lab,
                        question_number=i,
                        question_text=text,
                    )

            messages.success(request, f'Lab "{lab.lab_name}" updated successfully!')
            return redirect('lab_list')
    else:
        form = LabForm(instance=lab)
        
    questions = lab.questions.all()

    context = {
        'form': form,
        'lab': lab,
        'questions': questions,
    }
    return render(request, 'core/labs/edit.html', context)


@login_required
@require_POST
def lab_delete_view(request, lab_id):
    """Delete a lab and cascade delete all assignments and marks."""
    lab = get_object_or_404(Lab, id=lab_id, created_by=request.user)
    lab_name = lab.lab_name
    lab.delete()
    messages.success(request, f'Lab "{lab_name}" has been permanently deleted.')
    return redirect('lab_list')


# ═══════════════════════════════════════════════════════════════════════════
# MODULE 3: EXPERIMENT ASSIGNING
# ═══════════════════════════════════════════════════════════════════════════

@login_required
def experiment_assign_view(request):
    """Randomly assign experiments to students."""
    faculty = request.user
    labs = Lab.objects.filter(created_by=faculty)

    # Fetch recent assignments for history
    recent_assignments = Lab.objects.filter(
        created_by=faculty, assigned=True
    ).annotate(student_count=Count('experiments')).order_by('-date_of_conduct')[:5]

    assignment_results = None

    if request.method == 'POST':
        lab_id = request.POST.get('lab_id')
        lab = get_object_or_404(Lab, id=lab_id, created_by=faculty)
        questions = list(lab.questions.all())

        if not questions:
            messages.error(request, 'This lab has no questions. Add questions first.')
            return redirect('experiment_assign')

        # Get matching students
        students = Student.objects.filter(
            semester_year=faculty.semester_year,
            branch=faculty.branch,
            subject=faculty.subject_name,
        )

        if not students.exists():
            messages.warning(request, 'No students found for your semester/branch/subject.')
            return redirect('experiment_assign')

        assigned_count = 0
        skipped_count = 0
        newly_assigned = []

        for student in students:
            # Check if already assigned
            existing_experiment = StudentExperiment.objects.filter(student=student, lab=lab).first()
            if existing_experiment:
                skipped_count += 1
                newly_assigned.append(existing_experiment)
                continue

            # Randomly pick a question
            question = random.choice(questions)
            experiment = StudentExperiment.objects.create(
                student=student,
                lab=lab,
                assigned_question=question,
            )
            assigned_count += 1
            newly_assigned.append(experiment)

        # Mark lab as assigned
        if assigned_count > 0 and not lab.assigned:
            lab.assigned = True
            lab.save()

        if assigned_count > 0:
            messages.success(request, f'Experiments assigned to {assigned_count} student(s)!')
        if skipped_count > 0:
            messages.info(request, f'{skipped_count} student(s) already had assignments for this lab.')

        assignment_results = newly_assigned
        
        # We don't redirect so that we can show the assignment_results table immediately
        context = {
            'labs': labs,
            'recent_assignments': recent_assignments,
            'assignment_results': assignment_results,
            'selected_lab': lab,
        }
        return render(request, 'core/experiments/assign.html', context)

    context = {
        'labs': labs,
        'recent_assignments': recent_assignments,
    }
    return render(request, 'core/experiments/assign.html', context)


# ═══════════════════════════════════════════════════════════════════════════
# MODULE 4: MARKS (READ ONLY)
# ═══════════════════════════════════════════════════════════════════════════

@login_required
def marks_list_view(request):
    """Read-only marks listing with search, filter, and pagination."""
    faculty = request.user
    labs = Lab.objects.filter(created_by=faculty)

    marks_qs = Marks.objects.filter(lab__in=labs).select_related(
        'student', 'lab', 'faculty'
    )

    # Annotate with assigned question info
    # We'll fetch experiment data separately for display
    marks_data = []
    for mark in marks_qs:
        experiment = StudentExperiment.objects.filter(
            student=mark.student, lab=mark.lab
        ).select_related('assigned_question').first()

        marks_data.append({
            'mark': mark,
            'assigned_question': experiment.assigned_question if experiment else None,
        })

    # Search
    query = request.GET.get('q', '')
    if query:
        marks_qs = marks_qs.filter(
            Q(student__name__icontains=query) | Q(student__roll_no__icontains=query)
        )
        # Rebuild marks_data with filtered queryset
        marks_data = []
        for mark in marks_qs:
            experiment = StudentExperiment.objects.filter(
                student=mark.student, lab=mark.lab
            ).select_related('assigned_question').first()
            marks_data.append({
                'mark': mark,
                'assigned_question': experiment.assigned_question if experiment else None,
            })

    # Filter by lab
    lab_filter = request.GET.get('lab', '')
    if lab_filter:
        marks_qs = marks_qs.filter(lab_id=lab_filter)
        marks_data = [m for m in marks_data if str(m['mark'].lab_id) == lab_filter]

    # Pagination
    paginator = Paginator(marks_data, 25)
    page = request.GET.get('page')
    marks_page = paginator.get_page(page)

    context = {
        'marks_page': marks_page,
        'labs': labs,
        'query': query,
        'lab_filter': lab_filter,
    }
    return render(request, 'core/marks/list.html', context)


@login_required
def marks_export_csv(request):
    """Export marks as CSV."""
    faculty = request.user
    labs = Lab.objects.filter(created_by=faculty)
    marks_qs = Marks.objects.filter(lab__in=labs).select_related(
        'student', 'lab', 'faculty'
    )

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="marks_{faculty.subject_name}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Student Name', 'Roll No', 'Lab', 'Assigned Question',
        'Write Up', 'Execution', 'Viva', 'Total', 'Faculty',
    ])

    for mark in marks_qs:
        experiment = StudentExperiment.objects.filter(
            student=mark.student, lab=mark.lab
        ).select_related('assigned_question').first()

        question_text = ''
        if experiment and experiment.assigned_question:
            question_text = f"Q{experiment.assigned_question.question_number}: {experiment.assigned_question.question_text}"

        writer.writerow([
            mark.student.name,
            mark.student.roll_no,
            mark.lab.lab_name,
            question_text,
            mark.writeup_marks,
            mark.execution_marks,
            mark.viva_marks,
            mark.total_marks,
            mark.faculty.faculty_name if mark.faculty else '',
        ])

    return response


# ═══════════════════════════════════════════════════════════════════════════
# ALL STUDENTS MARKS (CONSOLIDATED)
# ═══════════════════════════════════════════════════════════════════════════

@login_required
def all_students_marks_view(request):
    """Consolidated marks across all labs with statistics."""
    faculty = request.user
    labs = Lab.objects.filter(created_by=faculty)

    marks_qs = Marks.objects.filter(lab__in=labs).select_related(
        'student', 'lab', 'faculty'
    )

    # Build display data
    marks_data = []
    for mark in marks_qs:
        experiment = StudentExperiment.objects.filter(
            student=mark.student, lab=mark.lab
        ).select_related('assigned_question').first()

        marks_data.append({
            'mark': mark,
            'assigned_question': experiment.assigned_question if experiment else None,
        })

    # Statistics
    stats = marks_qs.aggregate(
        avg_marks=Avg('total_marks'),
        max_marks=Max('total_marks'),
        min_marks=Min('total_marks'),
        total_entries=Count('id'),
    )

    # Unique students count
    total_students = marks_qs.values('student').distinct().count()

    context = {
        'marks_data': marks_data,
        'stats': {
            'avg_marks': round(stats['avg_marks'] or 0, 2),
            'max_marks': stats['max_marks'] or 0,
            'min_marks': stats['min_marks'] or 0,
            'total_students': total_students,
        },
    }
    return render(request, 'core/marks/all_students.html', context)


# ═══════════════════════════════════════════════════════════════════════════
# ROOT REDIRECT
# ═══════════════════════════════════════════════════════════════════════════

def root_redirect(request):
    """Redirect root URL to dashboard or login."""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')
