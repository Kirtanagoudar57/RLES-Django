"""
Management command to populate the database with sample data.

Usage:
    python manage.py seed_data
"""
import random
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from core.models import Faculty, Student, Lab, LabQuestion, StudentExperiment, Marks


class Command(BaseCommand):
    help = 'Seed the database with sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('--- Seeding database... ---\n')

        # ── Faculty ──────────────────────────────────────────────────────
        faculty1, _ = Faculty.objects.get_or_create(
            subject_name='Data Structures',
            defaults={
                'faculty_name': 'Dr. Sharma',
                'semester_year': 'sem05-2026',
                'branch': 'CSE',
            },
        )
        if _:
            faculty1.set_password('faculty123')
            faculty1.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Faculty: Dr. Sharma (Data Structures)'))

        faculty2, _ = Faculty.objects.get_or_create(
            subject_name='Operating Systems',
            defaults={
                'faculty_name': 'Prof. Kumar',
                'semester_year': 'sem05-2026',
                'branch': 'CSE',
            },
        )
        if _:
            faculty2.set_password('faculty123')
            faculty2.save()
            self.stdout.write(self.style.SUCCESS('  ✓ Faculty: Prof. Kumar (Operating Systems)'))

        # ── Students ─────────────────────────────────────────────────────
        student_data = [
            ('Alice Johnson', 'CSE2026001'),
            ('Bob Williams', 'CSE2026002'),
            ('Charlie Brown', 'CSE2026003'),
            ('Diana Prince', 'CSE2026004'),
            ('Edward Stone', 'CSE2026005'),
            ('Fiona Green', 'CSE2026006'),
            ('George Harris', 'CSE2026007'),
            ('Hannah Wilson', 'CSE2026008'),
            ('Ivan Moore', 'CSE2026009'),
            ('Julia Roberts', 'CSE2026010'),
        ]

        students = []
        for name, roll in student_data:
            # Create student for Data Structures
            s, created = Student.objects.get_or_create(
                roll_no=roll,
                defaults={
                    'name': name,
                    'semester_year': 'sem05-2026',
                    'branch': 'CSE',
                    'subject': 'Data Structures',
                    'created_by': faculty1,
                },
            )
            students.append(s)
            if created:
                self.stdout.write(f'  ✓ Student: {name} ({roll})')

        # ── Labs ─────────────────────────────────────────────────────────
        lab1, created = Lab.objects.get_or_create(
            lab_name='Lab 1 - Arrays & Linked Lists',
            created_by=faculty1,
            defaults={'date_of_conduct': date.today() - timedelta(days=14)},
        )
        if created:
            questions1 = [
                'Implement a dynamic array with resize operation.',
                'Create a singly linked list with insert, delete, and search.',
                'Implement a doubly linked list with reverse traversal.',
                'Write a program to merge two sorted linked lists.',
            ]
            for i, q in enumerate(questions1, 1):
                LabQuestion.objects.create(lab=lab1, question_number=i, question_text=q)
            self.stdout.write(self.style.SUCCESS(f'  ✓ Lab: {lab1.lab_name} (4 questions)'))

        lab2, created = Lab.objects.get_or_create(
            lab_name='Lab 2 - Stacks & Queues',
            created_by=faculty1,
            defaults={'date_of_conduct': date.today() - timedelta(days=7)},
        )
        if created:
            questions2 = [
                'Implement a stack using arrays and demonstrate push/pop.',
                'Implement a queue using linked list.',
                'Write a program for infix to postfix conversion.',
                'Implement a circular queue with full/empty detection.',
                'Evaluate a postfix expression using a stack.',
            ]
            for i, q in enumerate(questions2, 1):
                LabQuestion.objects.create(lab=lab2, question_number=i, question_text=q)
            self.stdout.write(self.style.SUCCESS(f'  ✓ Lab: {lab2.lab_name} (5 questions)'))

        lab3, created = Lab.objects.get_or_create(
            lab_name='Lab 3 - Trees',
            created_by=faculty1,
            defaults={'date_of_conduct': date.today()},
        )
        if created:
            questions3 = [
                'Implement a Binary Search Tree with insertion and search.',
                'Write tree traversal algorithms: inorder, preorder, postorder.',
                'Implement deletion in a BST.',
                'Find height and depth of a binary tree.',
            ]
            for i, q in enumerate(questions3, 1):
                LabQuestion.objects.create(lab=lab3, question_number=i, question_text=q)
            self.stdout.write(self.style.SUCCESS(f'  ✓ Lab: {lab3.lab_name} (4 questions)'))

        # ── Experiment Assignments ───────────────────────────────────────
        for lab in [lab1, lab2]:
            questions = list(lab.questions.all())
            for student in students:
                _, created = StudentExperiment.objects.get_or_create(
                    student=student,
                    lab=lab,
                    defaults={'assigned_question': random.choice(questions)},
                )

        self.stdout.write(self.style.SUCCESS('  ✓ Experiments assigned for Lab 1 & 2'))

        # ── Marks (for Lab 1 only) ───────────────────────────────────────
        for student in students:
            Marks.objects.get_or_create(
                student=student,
                lab=lab1,
                defaults={
                    'writeup_marks': Decimal(str(random.randint(5, 10))),
                    'execution_marks': Decimal(str(random.randint(5, 15))),
                    'viva_marks': Decimal(str(random.randint(3, 10))),
                    'faculty': faculty1,
                },
            )
        self.stdout.write(self.style.SUCCESS('  ✓ Marks entered for Lab 1'))

        self.stdout.write(self.style.SUCCESS('\n✅ Seed data complete!'))
        self.stdout.write('\n  Login credentials:')
        self.stdout.write('  ─────────────────────────────────────')
        self.stdout.write('  Subject: Data Structures')
        self.stdout.write('  Semester: sem05-2026')
        self.stdout.write('  Password: faculty123')
        self.stdout.write('  ─────────────────────────────────────\n')
