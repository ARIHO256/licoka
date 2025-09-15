# school_management/forms.py
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.models import Group

class CustomUserCreationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    group = forms.ModelChoiceField(queryset=Group.objects.all(), required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'group']

    def __init__(self, *args, **kwargs):
        group_queryset = kwargs.pop('group_queryset', Group.objects.all())
        super().__init__(*args, **kwargs)
        self.fields['group'].queryset = group_queryset

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
            user.groups.add(self.cleaned_data['group'])
        return user