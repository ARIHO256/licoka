from django import forms
from django.forms import inlineformset_factory
from .models import StudentApplication, ParentDetail, Subject, ALevelCombination

class ApplicationForm(forms.ModelForm):
    optional_subjects = forms.ModelMultipleChoiceField(
        queryset=Subject.objects.filter(level='O', is_compulsory=False),
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )
    combination = forms.ModelChoiceField(
        queryset=ALevelCombination.objects.all(),
        required=False,
        empty_label="Select a combination",
    )

    class Meta:
        model = StudentApplication
        fields = (
            'first_name', 'last_name', 'date_of_birth', 'gender', 'level',
            'class_applying', 'former_school', 'place_of_residence',
            'place_of_origin', 'district', 'county', 'sub_county', 'village',
            'chronic_disease', 'photo', 'birth_certificate', 'pass_slip',
            'optional_subjects', 'combination',
        )
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'level': forms.Select(attrs={'id': 'id_level'}),
            'class_applying': forms.Select(attrs={'id': 'id_class_applying'}),
            'chronic_disease': forms.Textarea(attrs={'rows': 3}),
            'photo': forms.FileInput(),
            'birth_certificate': forms.FileInput(),
            'pass_slip': forms.FileInput(),
        }

    def clean(self):
        cleaned_data = super().clean()
        level = cleaned_data.get('level')
        optional_subjects = cleaned_data.get('optional_subjects')
        combination = cleaned_data.get('combination')
        class_applying = cleaned_data.get('class_applying')

        if level == 'O':
            if optional_subjects and len(optional_subjects) > 3:
                self.add_error('optional_subjects', 'You can select up to 3 optional subjects.')
            if class_applying and class_applying not in ['S1', 'S2', 'S3', 'S4']:
                self.add_error('class_applying', 'Invalid class for O Level.')
        elif level == 'A':
            if not combination:
                self.add_error('combination', 'A combination is required for A Level.')
            if class_applying and class_applying not in ['S5', 'S6']:
                self.add_error('class_applying', 'Invalid class for A Level.')
            if optional_subjects:
                self.add_error('optional_subjects', 'Optional subjects are not applicable for A Level.')

        return cleaned_data

class ParentDetailForm(forms.ModelForm):
    class Meta:
        model = ParentDetail
        fields = ('parent_first_name', 'parent_last_name', 'relation', 'contact_number', 'occupation', 'email')
        widgets = {
            'parent_first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'parent_last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'relation': forms.Select(attrs={'class': 'form-control'}),
            'contact_number': forms.TextInput(attrs={'class': 'form-control'}),
            'occupation': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        parent_first_name = cleaned_data.get('parent_first_name')
        parent_last_name = cleaned_data.get('parent_last_name')
        if hasattr(self, 'instance') and getattr(self.instance, 'application', None):
            student = self.instance.application
            if (parent_first_name and parent_last_name and
                parent_first_name == student.first_name and parent_last_name == student.last_name):
                raise forms.ValidationError("Parent name cannot match the student's name.")
        return cleaned_data

ParentDetailFormSet = inlineformset_factory(
    StudentApplication,
    ParentDetail,
    form=ParentDetailForm,
    fields=('parent_first_name', 'parent_last_name', 'relation', 'contact_number', 'occupation', 'email'),
    extra=1,
    max_num=3,
    can_delete=True,
    min_num=1,
)

class ApplicationApprovalForm(forms.ModelForm):
    class Meta:
        model = StudentApplication
        fields = ('status',)
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

class SubjectAssignmentForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ('name', 'code', 'level', 'is_compulsory', 'teacher')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'level': forms.Select(attrs={'class': 'form-control'}),
            'is_compulsory': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'teacher': forms.Select(attrs={'class': 'form-control'}),
        }