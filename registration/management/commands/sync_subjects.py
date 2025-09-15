from django.core.management.base import BaseCommand
from admissions.models import Subject as AdmissionSubject, StudentApplication, StudentSubject
from registration.models import Subject as RegistrationSubject

class Command(BaseCommand):
    help = 'Synchronize subjects and link to a student application'

    def add_arguments(self, parser):
        parser.add_argument('--student-id', type=int, help='ID of the StudentApplication to link subjects to')

    def handle(self, *args, **kwargs):
        student_id = kwargs.get('student_id')
        
        # Define subjects
        default_subjects = [
            {'name': 'Mathematics', 'code': 'MATH', 'level': 'O', 'is_compulsory': True},
            {'name': 'English', 'code': 'ENG', 'level': 'O', 'is_compulsory': True},
            {'name': 'Geography', 'code': 'GEO', 'level': 'O', 'is_compulsory': False},
            {'name': 'History', 'code': 'HIST', 'level': 'O', 'is_compulsory': False},
            {'name': 'Physics', 'code': 'PHY', 'level': 'A', 'is_compulsory': True},
            {'name': 'Chemistry', 'code': 'CHEM', 'level': 'A', 'is_compulsory': True},
            {'name': 'Economics', 'code': 'ECON', 'level': 'A', 'is_compulsory': False},
        ]
        
        # Create admissions.Subject records
        for subj in default_subjects:
            adm_subj, created = AdmissionSubject.objects.get_or_create(
                name=subj['name'],
                code=subj['code'],
                level=subj['level'],
                defaults={'is_compulsory': subj['is_compulsory']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created admissions.Subject: {adm_subj.name}'))
            else:
                self.stdout.write(self.style.NOTICE(f'Found existing admissions.Subject: {adm_subj.name}'))
            
            # Create registration.Subject for optional subjects only
            if not subj['is_compulsory']:
                reg_subj, created = RegistrationSubject.objects.get_or_create(
                    name=subj['name'],
                    level=subj['level'],
                    defaults={'is_compulsory': False}
                )
                if created:
                    self.stdout.write(self.style.SUCCESS(f'Created registration.Subject: {reg_subj.name}'))
                else:
                    self.stdout.write(self.style.NOTICE(f'Found existing registration.Subject: {reg_subj.name}'))

        self.stdout.write(self.style.SUCCESS('Synchronized subjects'))

        if student_id:
            try:
                student_app = StudentApplication.objects.get(id=student_id, status='approved')
                # Clear existing StudentSubject records
                StudentSubject.objects.filter(application=student_app).delete()
                # Link all subjects for the student's level
                adm_subjects = AdmissionSubject.objects.filter(level=student_app.level)
                for subj in adm_subjects:
                    StudentSubject.objects.create(application=student_app, subject=subj)
                    self.stdout.write(self.style.SUCCESS(f'Linked subject: {subj.name} to student ID {student_id}'))
                self.stdout.write(self.style.SUCCESS(f'Linked subjects to student application ID {student_id}'))
            except StudentApplication.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'StudentApplication with ID {student_id} not found or not approved'))
        else:
            self.stdout.write(self.style.WARNING('No student ID provided; only synchronized subjects'))