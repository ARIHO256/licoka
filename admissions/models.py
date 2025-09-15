from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    level = models.CharField(max_length=1, choices=(('O', 'O Level'), ('A', 'A Level')))
    is_compulsory = models.BooleanField(default=False)
    teacher = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'groups__name': 'Teacher'},
        related_name='subjects_taught'
    )

    def __str__(self):
        return f"{self.name} ({self.code})"

    class Meta:
        verbose_name = "Subject"
        verbose_name_plural = "Subjects"

class ALevelCombination(models.Model):
    name = models.CharField(max_length=50)
    subjects = models.ManyToManyField(Subject)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "A Level Combination"
        verbose_name_plural = "A Level Combinations"

class ParentDetail(models.Model):
    RELATION_CHOICES = (
        ('Father', 'Father'),
        ('Mother', 'Mother'),
        ('Guardian', 'Guardian'),
    )
    application = models.ForeignKey(
        'StudentApplication',
        on_delete=models.CASCADE,
        related_name='parent_details'
    )
    parent_first_name = models.CharField(max_length=50)
    parent_last_name = models.CharField(max_length=50)
    relation = models.CharField(max_length=20, choices=RELATION_CHOICES)
    contact_number = models.CharField(max_length=15)
    occupation = models.CharField(max_length=100, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)

    def __str__(self):
        return f"{self.parent_first_name} {self.parent_last_name} ({self.get_relation_display()})"

    class Meta:
        verbose_name = "Parent Detail"
        verbose_name_plural = "Parent Details"

class StudentApplication(models.Model):
    LEVEL_CHOICES = (
        ('O', 'O Level'),
        ('A', 'A Level'),
    )
    CLASS_CHOICES = (
        ('S1', 'Senior 1'),
        ('S2', 'Senior 2'),
        ('S3', 'Senior 3'),
        ('S4', 'Senior 4'),
        ('S5', 'Senior 5'),
        ('S6', 'Senior 6'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=1, choices=(('M', 'Male'), ('F', 'Female')))
    level = models.CharField(max_length=1, choices=LEVEL_CHOICES)
    class_applying = models.CharField(max_length=2, choices=CLASS_CHOICES)
    former_school = models.CharField(max_length=100)
    place_of_residence = models.CharField(max_length=100)
    place_of_origin = models.CharField(max_length=100)
    district = models.CharField(max_length=50)
    county = models.CharField(max_length=50)
    sub_county = models.CharField(max_length=50)
    village = models.CharField(max_length=50)
    chronic_disease = models.CharField(max_length=100, blank=True, null=True)
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    birth_certificate = models.FileField(upload_to='certificates/', blank=True, null=True)
    pass_slip = models.FileField(upload_to='pass_slips/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admission_number = models.CharField(max_length=10, unique=True, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_applications',
        limit_choices_to={'groups__name__in': ['Headteacher', 'DOS']}
    )
    rejected_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='rejected_applications',
        limit_choices_to={'groups__name__in': ['Headteacher', 'DOS']}
    )
    combination = models.ForeignKey(
        ALevelCombination,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='applications'
    )

    def generate_admission_number(self):
        prefix = "LCK-"
        last_application = StudentApplication.objects.filter(
            admission_number__startswith=prefix
        ).order_by('-admission_number').first()
        if last_application and last_application.admission_number:
            try:
                last_number = int(last_application.admission_number.replace(prefix, ""))
                new_number = last_number + 1
            except ValueError:
                new_number = 1
        else:
            new_number = 1
        return f"{prefix}{new_number:05d}"

    def save(self, *args, **kwargs):
        import logging
        logger = logging.getLogger(__name__)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    class Meta:
        verbose_name = "Student Application"
        verbose_name_plural = "Student Applications"

class StudentSubject(models.Model):
    application = models.ForeignKey(
        'StudentApplication',
        on_delete=models.CASCADE,
        related_name='selected_subjects'
    )
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.application} - {self.subject}"

    class Meta:
        unique_together = ('application', 'subject')
        verbose_name = "Student Subject"
        verbose_name_plural = "Student Subjects"