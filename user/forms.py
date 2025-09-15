from django import forms
from django.forms import ModelForm
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, CATEGORY_USER
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.forms import UserCreationForm, UserChangeForm

class EditUserProfileForm(ModelForm):
    username = forms.CharField(max_length=150, required=True)
    full_names = forms.CharField(max_length=100)
    password1 = forms.CharField(widget=forms.PasswordInput, required=False)
    password2 = forms.CharField(widget=forms.PasswordInput, required=False)
    category = forms.ChoiceField(choices=CATEGORY_USER, required=True)
    address = forms.CharField(max_length=255, required=True)
    whatsapp_no = forms.CharField(max_length=15, required=True, label="WhatsApp Number")
    image = forms.ImageField(required=False)

    class Meta:
        model = Profile
        fields = ['username', 'full_names', 'password1', 'password2', 'category', 'address', 'whatsapp_no', 'image']

    def __init__(self, *args, **kwargs):
        user_instance = kwargs.pop('user_instance', None)
        super().__init__(*args, **kwargs)
        
        if user_instance:
            self.fields['username'].initial = user_instance.username

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.staff
        
        user.username = self.cleaned_data['username']
        password1 = self.cleaned_data['password1']
        password2 = self.cleaned_data['password2']
        
        if password1 and password1 == password2:
            user.set_password(password1)
        
        if commit:
            user.save()
            profile.save()
        
        return profile


class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))


# class CustomAuthenticationForm(AuthenticationForm):
#     # category = forms.ChoiceField(choices=CATEGORY_USER, required=True)  # Add your category choices here

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         for field in self.fields.values():
#             field.widget.attrs['class'] = 'form-control'

class CreateUserProfileForm(UserCreationForm):
    full_names = forms.CharField(max_length=100)
    category = forms.ChoiceField(choices=CATEGORY_USER, required=True)
    address = forms.CharField(max_length=255, required=True)
    whatsapp_no = forms.CharField(max_length=15, required=True)
    image = forms.ImageField(required=False)

    class Meta:
        model = User
        fields = ['username', 'full_names', 'password1', 'password2', 'category', 'address','whatsapp_no', 'image']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
