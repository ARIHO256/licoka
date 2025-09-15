# F:\lck_project\licoka\admissions\admin.py
from django.contrib import admin
from .models import Subject, ALevelCombination, ParentDetail, StudentApplication, StudentSubject

# admin.site.register(ParentDetail)
admin.site.register(Subject)
admin.site.register(ALevelCombination)
admin.site.register(ParentDetail)
admin.site.register(StudentApplication)
admin.site.register(StudentSubject)