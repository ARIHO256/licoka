# F:\lck_project\licoka\boarding\forms.py
from django import forms
from .models import BoardingApproval
from django.contrib.auth.models import User

class BoardingApprovalForm(forms.ModelForm):
    class Meta:
        model = BoardingApproval
        fields = ['student', 'approved', 'approval_date', 'approved_by']
        widgets = {
            'approval_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'approved_by': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['approved_by'].queryset = User.objects.filter(groups__name__in=['Warden', 'Headteacher', 'Principal'])
        if user and not user.groups.filter(name__in=['Warden', 'Headteacher', 'Principal']).exists():
            self.fields['approved_by'].disabled = True
        elif user:
            self.fields['approved_by'].initial = user