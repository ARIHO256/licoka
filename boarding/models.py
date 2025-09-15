# F:\lck_project\licoka\boarding\models.py
from django.db import models
from django.contrib.auth.models import User

class BoardingApproval(models.Model):
    student = models.ForeignKey('registration.Student', on_delete=models.CASCADE)
    approved = models.BooleanField(default=False)
    approval_date = models.DateTimeField(blank=True, null=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, limit_choices_to={'groups__name__in': ['Warden', 'Headteacher', 'Principal']})

    def __str__(self):
        return f"{self.student} - {'Approved' if self.approved else 'Pending'}"

    class Meta:
        verbose_name = "Boarding Approval"
        verbose_name_plural = "Boarding Approvals"