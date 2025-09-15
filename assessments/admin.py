# F:\lck_project\licoka\assessments\admin.py
from django.contrib import admin
from .models import Exam, Result, OverallPerformance

admin.site.register(Exam)
admin.site.register(Result)
admin.site.register(OverallPerformance)