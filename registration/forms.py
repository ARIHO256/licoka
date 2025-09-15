from django import forms
from django.forms import ModelForm
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

from .models import Student, Class, Subject, StudentRegistration
from admissions.models import StudentApplication, StudentSubject, Subject as AdmissionSubject

class StudentRegistrationForm(ModelForm):
    subjects = forms.ModelMultipleChoiceField(
        queryset=None,  # Set to None initially
        widget=forms.CheckboxSelectMultiple,
        required=False,
        help_text="Select up to 3 optional subjects."
    )

    def __init__(self, *args, approved_applications=None, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        # Set default subjects queryset (all optional subjects)
        self.fields['subjects'].queryset = Subject.objects.filter(is_compulsory=False)
        logger.debug(f"Initial subjects queryset: {[s.name for s in self.fields['subjects'].queryset]}")
        
        if approved_applications:
            self.fields['student'].queryset = Student.objects.filter(application__in=approved_applications)
        
        # Filter classes and subjects based on student's application
        student = None
        if self.instance.pk and self.instance.student:
            student = self.instance.student
        elif 'student' in self.data:
            try:
                student_id = self.data.get('student')
                student = Student.objects.get(id=student_id)
            except Student.DoesNotExist:
                logger.warning("Student ID in form data does not exist")
        elif 'initial' in kwargs and 'student' in kwargs['initial']:
            student = kwargs['initial']['student']

        if student and student.application:
            class_level = student.application.class_applying
            level = student.application.level
            logger.debug(f"Student: {student}, Level: {level}, Class: {class_level}")
            self.fields['current_class'].queryset = Class.objects.filter(level=class_level)
            self.fields['subjects'].queryset = Subject.objects.filter(level=level, is_compulsory=False)
            logger.debug(f"Filtered optional subjects for level {level}: {[s.name for s in self.fields['subjects'].queryset]}")
            
            # Pre-populate optional subjects from admission
            if not self.instance.pk:  # Only for new registrations
                admission_subjects = StudentSubject.objects.filter(
                    application=student.application,
                    subject__level=level,
                    subject__is_compulsory=False
                )
                admission_subject_ids = admission_subjects.values_list('subject__id', flat=True)
                logger.debug(f"Admission subjects (admissions.Subject IDs): {list(admission_subject_ids)}")
                
                # Map admissions.Subject to registration.Subject
                registration_subject_ids = []
                for adm_subject in admission_subjects:
                    reg_subject, created = Subject.objects.get_or_create(
                        name=adm_subject.subject.name,
                        level=adm_subject.subject.level,
                        defaults={'is_compulsory': False}
                    )
                    if created:
                        logger.debug(f"Created registration.Subject: {reg_subject.name}")
                    registration_subject_ids.append(reg_subject.id)
                
                logger.debug(f"Mapped registration.Subject IDs: {registration_subject_ids}")
                self.fields['subjects'].initial = registration_subject_ids
                if not registration_subject_ids:
                    logger.warning(f"No matching registration subjects found for student {student}")

    class Meta:
        model = StudentRegistration
        fields = ['student', 'current_class', 'term', 'subjects']
        widgets = {
            'student': forms.HiddenInput(),
            'current_class': forms.Select(attrs={'class': 'form-select'}),
            'term': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        term = cleaned_data.get('term')
        current_class = cleaned_data.get('current_class')
        subjects = cleaned_data.get('subjects')

        if student and student.application.status != 'approved':
            raise forms.ValidationError("Only students with approved applications can be registered.")
        if not current_class:
            raise forms.ValidationError("A class must be assigned.")
        if student and current_class and student.application.class_applying != current_class.level:
            raise forms.ValidationError("Selected class does not match the application class level.")
        if subjects and len(subjects) > 3:
            raise forms.ValidationError("You can select up to 3 optional subjects.")
        if student and term:
            existing = StudentRegistration.objects.filter(
                student=student,
                term=term,
                registered_at__year=timezone.now().year
            )
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                raise forms.ValidationError(f"{student} is already registered for {term} this year.")
        
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.registered_by = self.user
        logger.debug(f"Saving registration for student: {instance.student}, Term: {instance.term}")
        
        if commit:
            try:
                instance.save()
                # Save optional subjects only
                if instance.student and instance.student.application:
                    selected_subjects = self.cleaned_data.get('subjects', Subject.objects.none())
                    logger.debug(f"Selected optional subjects: {[s.name for s in selected_subjects]}")
                    instance.subjects.set(selected_subjects)
                    logger.debug(f"Saved optional subjects for {instance.student}: {[s.name for s in selected_subjects]}")
                else:
                    logger.warning("No student or application data available")
                
                self.save_m2m()
            except Exception as e:
                logger.error(f"Error saving registration for student {instance.student}: {str(e)}")
                raise
        
        return instance

class ClassAssignmentForm(ModelForm):
    class Meta:
        model = Class
        fields = ['level', 'stream', 'class_teacher']
        widgets = {
            'level': forms.Select(attrs={'class': 'form-select'}),
            'stream': forms.Select(attrs={'class': 'form-select'}),
            'class_teacher': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['class_teacher'].queryset = User.objects.filter(groups__name='Class Teacher')
        self.fields['class_teacher'].required = False

    def clean(self):
        cleaned_data = super().clean()
        level = cleaned_data.get('level')
        stream = cleaned_data.get('stream')
        instance = self.instance
        if level and stream:
            existing = Class.objects.filter(level=level, stream=stream)
            if instance.pk:
                existing = existing.exclude(pk=instance.pk)
            if existing.exists():
                self.add_error('stream', f"A class with level {level} and stream {stream} already exists.")
        return cleaned_data