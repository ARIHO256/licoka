from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.db.utils import IntegrityError
import logging

logger = logging.getLogger(__name__)

TERM_CHOICES = (
    ('1', 'Term 1'),
    ('2', 'Term 2'),
    ('3', 'Term 3'),
)

STREAM_CHOICES = (
    ('G', 'Stream G'),
    ('W', 'Stream W'),
    ('B', 'Stream B'),
)

class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    level = models.CharField(default="N", max_length=1, choices=(('O', 'O Level'), ('A', 'A Level')))
    is_compulsory = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.get_level_display()})"

    class Meta:
        verbose_name = "Subject"
        verbose_name_plural = "Subjects"

class Class(models.Model):
    level = models.CharField(
        max_length=2,
        choices=(('S1', 'Senior 1'), ('S2', 'Senior 2'), ('S3', 'Senior 3'),
                 ('S4', 'Senior 4'), ('S5', 'Senior 5'), ('S6', 'Senior 6')),
        help_text="Select the class level."
    )
    stream = models.CharField(
        max_length=1,
        choices=STREAM_CHOICES,
        help_text="Select the stream (G, W, or B)."
    )
    class_teacher = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'groups__name': 'Class Teacher'},
        related_name='classes_taught',
        help_text="Select the class teacher."
    )

    def __str__(self):
        return f"{self.get_level_display()} {self.get_stream_display()}"

    class Meta:
        verbose_name = "Class"
        verbose_name_plural = "Classes"
        unique_together = ['level', 'stream']

class Student(models.Model):
    application = models.OneToOneField('admissions.StudentApplication', on_delete=models.CASCADE)
    admission_number = models.CharField(max_length=10, unique=True, null=True)
    financial_clearance = models.BooleanField(default=False)
    boarding_approval = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if self.application and self.application.admission_number:
            self.admission_number = self.application.admission_number
        try:
            super().save(*args, **kwargs)
        except IntegrityError as e:
            logger.error(f"Error saving Student for application {self.application.pk}: {e}")
            raise

    def __str__(self):
        return f"{self.application.first_name} {self.application.last_name} ({self.admission_number})"

    class Meta:
        verbose_name = "Student"
        verbose_name_plural = "Students"

class StudentRegistration(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='registrations')
    current_class = models.ForeignKey(Class, on_delete=models.SET_NULL, null=True)
    term = models.CharField(max_length=10, choices=TERM_CHOICES)
    subjects = models.ManyToManyField(Subject, related_name='registrations')
    registered_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'groups__name__in': ['Headteacher', 'DOS']},
        related_name='student_registrations'
    )
    registered_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Student Registration"
        verbose_name_plural = "Student Registrations"
        unique_together = ['student', 'term', 'registered_at']

    def __str__(self):
        return f"{self.student} - {self.get_term_display()} {self.registered_at.year}"

class Permit(models.Model):
    registration = models.OneToOneField(StudentRegistration, on_delete=models.CASCADE, related_name='permit')
    permit_number = models.CharField(max_length=20, unique=True)
    issued_date = models.DateTimeField(default=timezone.now)
    student_name = models.CharField(max_length=100, blank=True)
    admission_number = models.CharField(max_length=10, blank=True)
    class_level = models.CharField(max_length=2, blank=True)
    stream = models.CharField(max_length=1, blank=True)
    term = models.CharField(max_length=10, blank=True)
    subjects_offered = models.TextField(blank=True)
    class_teacher_name = models.CharField(max_length=100, blank=True, null=True)

    def generate_permit_number(self):
        prefix = "PER-"
        last_permit = Permit.objects.filter(
            permit_number__startswith=prefix
        ).order_by('-permit_number').first()
        if last_permit and last_permit.permit_number:
            try:
                last_number = int(last_permit.permit_number.replace(prefix, ""))
                new_number = last_number + 1
            except (ValueError, TypeError):
                new_number = 1
        else:
            new_number = 1
        return f"{prefix}{new_number:04d}"

    def save(self, *args, **kwargs):
        from admissions.models import Subject as AdmissionSubject
        if not self.permit_number:
            self.permit_number = self.generate_permit_number()
        
        registration = self.registration
        student = registration.student
        application = student.application
        
        # Populate permit details
        self.student_name = f"{application.first_name} {application.last_name}"
        self.admission_number = student.admission_number
        self.class_level = registration.current_class.level if registration.current_class else application.class_applying
        self.stream = registration.current_class.stream if registration.current_class else ''
        self.term = registration.term
        self.class_teacher_name = (
            f"{registration.current_class.class_teacher.get_full_name()}"
            if registration.current_class and registration.current_class.class_teacher
            else None
        )
        
        # Fetch compulsory subjects from admissions.Subject
        compulsory_subjects = AdmissionSubject.objects.filter(
            level=application.level,
            is_compulsory=True
        )
        logger.debug(f"Compulsory subjects for level {application.level}: {[s.name for s in compulsory_subjects]}")
        
        # Fetch optional subjects from registration.subjects
        optional_subjects = registration.subjects.all()
        logger.debug(f"Optional subjects: {[s.name for s in optional_subjects]}")
        
        # Combine subjects for subjects_offered
        all_subject_names = [s.name for s in compulsory_subjects] + [s.name for s in optional_subjects]
        self.subjects_offered = ", ".join(all_subject_names) if all_subject_names else "No subjects assigned"
        logger.debug(f"Permit subjects_offered: {self.subjects_offered}")
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.permit_number} - {self.student_name}"

    class Meta:
        verbose_name = "Class Permit"
        verbose_name_plural = "Class Permits"