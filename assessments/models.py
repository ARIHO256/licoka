from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User
import logging

# Set up logging
logger = logging.getLogger(__name__)

class Exam(models.Model):
    CLASS_CHOICES = (
        ('S1', 'Senior 1'),
        ('S2', 'Senior 2'),
        ('S3', 'Senior 3'),
        ('S4', 'Senior 4'),
        ('S5', 'Senior 5'),
        ('S6', 'Senior 6'),
    )
    name = models.CharField(max_length=100)  # e.g., Term 1 Midterm
    class_level = models.CharField(max_length=2, choices=CLASS_CHOICES)
    term = models.CharField(
        max_length=10,
        choices=(('1', 'Term 1'), ('2', 'Term 2'), ('3', 'Term 3')),
        default='1'
    )
    exam_date = models.DateField()
    subjects = models.ManyToManyField('admissions.Subject')
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'groups__name': 'DOS'},
        related_name='created_exams'
    )

    def __str__(self):
        return f"{self.name} - {self.get_class_level_display()} - Term {self.term}"

    class Meta:
        verbose_name = "Exam"
        verbose_name_plural = "Exams"

class Result(models.Model):
    student = models.ForeignKey('registration.Student', on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    subject = models.ForeignKey('admissions.Subject', on_delete=models.CASCADE)
    marks_obtained = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    grade = models.CharField(max_length=2, blank=True)
    comments = models.TextField(blank=True, null=True)
    entered_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'groups__name': 'Teacher'},
        related_name='entered_results'
    )

    def save(self, *args, **kwargs):
        percentage = self.marks_obtained
        if percentage >= 80:
            self.grade = 'A'
        elif percentage >= 65:
            self.grade = 'B'
        elif percentage >= 50:
            self.grade = 'C'
        elif percentage >= 40:
            self.grade = 'D'
        else:
            self.grade = 'F'
        logger.debug(f"Result saved for {self.student} - {self.subject} - Grade: {self.grade}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student} - {self.exam} - {self.subject} - {self.marks_obtained}"

    class Meta:
        unique_together = ('student', 'exam', 'subject')
        verbose_name = "Result"
        verbose_name_plural = "Results"

class OverallPerformance(models.Model):
    RESULT_CHOICES = (
        ('Result 1', 'Result 1'),
        ('Result 2', 'Result 2'),
        ('Result 3', 'Result 3'),
        ('Failed', 'Failed'),
    )
    student = models.ForeignKey('registration.Student', on_delete=models.CASCADE)
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    average_marks = models.FloatField()
    result = models.CharField(max_length=20, choices=RESULT_CHOICES)

    def save(self, *args, **kwargs):
        results = Result.objects.filter(student=self.student, exam=self.exam)
        if results:
            total_marks = sum(r.marks_obtained for r in results)
            self.average_marks = total_marks / results.count()
            if self.average_marks >= 75:
                self.result = 'Result 1'
            elif self.average_marks >= 60:
                self.result = 'Result 2'
            elif self.average_marks >= 50:
                self.result = 'Result 3'
            else:
                self.result = 'Failed'
            logger.debug(f"OverallPerformance for {self.student} - Exam: {self.exam} - Average: {self.average_marks:.2f} - Result: {self.result}")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student} - {self.exam} - {self.result}"

    class Meta:
        verbose_name = "Overall Performance"
        verbose_name_plural = "Overall Performances"