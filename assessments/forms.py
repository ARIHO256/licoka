from django import forms
from django.forms import inlineformset_factory
from .models import Exam, Result
from admissions.models import Subject
from registration.models import Student, Class, StudentRegistration
from django.contrib.auth.models import User

class ExamForm(forms.ModelForm):
    class Meta:
        model = Exam
        fields = ['name', 'class_level', 'term', 'exam_date', 'subjects', 'created_by']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'class_level': forms.Select(attrs={'class': 'form-select'}),
            'term': forms.Select(attrs={'class': 'form-select'}),
            'exam_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'subjects': forms.CheckboxSelectMultiple(),
            'created_by': forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['created_by'].queryset = User.objects.filter(groups__name='DOS')
        if user:
            if user.groups.filter(name='DOS').exists():
                self.fields['created_by'].initial = user
            else:
                self.fields['created_by'].disabled = True

    def clean(self):
        cleaned_data = super().clean()
        subjects = cleaned_data.get('subjects')
        class_level = cleaned_data.get('class_level')
        term = cleaned_data.get('term')
        
        if subjects and class_level and term:
            # Determine expected level (O-level for S1-S4, A-level for S5-S6)
            class_name = class_level.lower()
            expected_level = 'O' if class_name in ['s1', 's2', 's3', 's4'] else 'A'
            
            # Check if subjects' level matches the expected level
            invalid_subjects = subjects.exclude(level=expected_level)
            if invalid_subjects.exists():
                self.add_error(
                    'subjects',
                    f"Subjects {', '.join(s.name for s in invalid_subjects)} are not offered at {expected_level}-level, required for {class_level}."
                )
            
            # Ensure at least one student is registered in a stream matching the class level
            class_streams = Class.objects.filter(level=class_level)
            if not StudentRegistration.objects.filter(
                current_class__in=class_streams,
                term=term
            ).exists():
                self.add_error('class_level', f"No students are registered in any stream of {class_level} for Term {term}.")
        
        return cleaned_data

class ResultForm(forms.ModelForm):
    class Meta:
        model = Result
        fields = ['student', 'subject', 'marks_obtained', 'comments', 'entered_by']
        widgets = {
            'student': forms.HiddenInput(),
            'subject': forms.HiddenInput(),
            'marks_obtained': forms.NumberInput(attrs={'min': 0, 'max': 100, 'class': 'form-control'}),
            'comments': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'entered_by': forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['entered_by'].queryset = User.objects.filter(groups__name='Teacher')
        if user and user.groups.filter(name='Teacher').exists():
            self.fields['subject'].queryset = Subject.objects.filter(teacher=user)
            self.fields['entered_by'].initial = user
            self.fields['entered_by'].disabled = True
        elif user:
            self.fields['entered_by'].disabled = True

ResultFormSet = inlineformset_factory(
    Exam,
    Result,
    form=ResultForm,
    fields=('student', 'subject', 'marks_obtained', 'comments', 'entered_by'),
    extra=0,
    can_delete=False,
    widgets={
        'marks_obtained': forms.NumberInput(attrs={'min': 0, 'max': 100, 'class': 'form-control'}),
        'comments': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
    }
)