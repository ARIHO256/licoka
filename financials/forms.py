from django import forms
from .models import StudentAccount, FeeStructure, ClearanceCard, MealCard, StudentPass
from django.db.models import Q, Sum
from registration.models import Student
from django.contrib.auth.models import User

class FeeStructureForm(forms.ModelForm):
    class Meta:
        model = FeeStructure
        fields = ['name', 'amount', 'is_fixed', 'class_level', 'term', 'academic_year']
        widgets = {
            'class_level': forms.Select(choices=(('', 'All Classes'),) + FeeStructure.CLASS_CHOICES, attrs={'class': 'form-select'}),
            'term': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_fixed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'academic_year': forms.NumberInput(attrs={'class': 'form-control'}),
        }

class StudentAccountForm(forms.ModelForm):
    class Meta:
        model = StudentAccount
        fields = ['student', 'fee', 'amount_paid', 'payment_date', 'cleared']
        widgets = {
            'student': forms.HiddenInput(),
            'fee': forms.Select(attrs={'class': 'form-select'}),
            'amount_paid': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'payment_date': forms.HiddenInput(),
            'cleared': forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if 'student' in self.data:
            try:
                student_id = self.data.get('student')
                student = Student.objects.get(id=student_id)
                class_level = student.application.class_applying
                latest_registration = student.registrations.order_by('-registered_at').first()
                term = latest_registration.term if latest_registration else '1'
                academic_year = student.application.created_at.year
                self.fields['fee'].queryset = FeeStructure.objects.filter(
                    Q(class_level=class_level) | Q(class_level__isnull=True),
                    term=term,
                    academic_year=academic_year
                )
            except (Student.DoesNotExist, ValueError):
                self.fields['fee'].queryset = FeeStructure.objects.none()
        elif self.instance.pk and self.instance.student:
            class_level = self.instance.student.application.class_applying
            latest_registration = self.instance.student.registrations.order_by('-registered_at').first()
            term = latest_registration.term if latest_registration else '1'
            academic_year = self.instance.student.application.created_at.year
            self.fields['fee'].queryset = FeeStructure.objects.filter(
                Q(class_level=class_level) | Q(class_level__isnull=True),
                term=term,
                academic_year=academic_year
            )
        else:
            self.fields['fee'].queryset = FeeStructure.objects.none()

    def clean_amount_paid(self):
        amount_paid = self.cleaned_data['amount_paid']
        if amount_paid < 0:
            raise forms.ValidationError("Amount paid cannot be negative.")
        return amount_paid

    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        fee = cleaned_data.get('fee')
        if student and fee:
            class_level = student.application.class_applying
            latest_registration = student.registrations.order_by('-registered_at').first()
            term = latest_registration.term if latest_registration else fee.term
            academic_year = student.application.created_at.year
            if not FeeStructure.objects.filter(
                Q(id=fee.id),
                Q(class_level=class_level) | Q(class_level__isnull=True),
                term=term,
                academic_year=academic_year
            ).exists():
                self.add_error('fee', "Selected fee does not apply to this student's class or term.")
        return cleaned_data

class ClearanceCardForm(forms.ModelForm):
    class Meta:
        model = ClearanceCard
        fields = ['student', 'term', 'academic_year', 'cleared', 'issued_by']
        widgets = {
            'term': forms.Select(attrs={'class': 'form-select'}),
            'issued_by': forms.HiddenInput(),
            'student': forms.HiddenInput(),
            'academic_year': forms.NumberInput(attrs={'class': 'form-control'}),
            'cleared': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['issued_by'].queryset = User.objects.filter(groups__name='Bursar')
        self.fields['issued_by'].required = False
        if user and user.groups.filter(name='Bursar').exists():
            self.fields['issued_by'].initial = user

class MealCardForm(forms.ModelForm):
    class Meta:
        model = MealCard
        fields = ['student', 'term', 'academic_year', 'is_valid', 'issued_by']
        widgets = {
            'student': forms.HiddenInput(),
            'term': forms.Select(attrs={'class': 'form-select'}),
            'academic_year': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_valid': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'issued_by': forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['issued_by'].queryset = User.objects.filter(groups__name='Bursar')
        self.fields['issued_by'].required = False
        if user and user.groups.filter(name='Bursar').exists():
            self.fields['issued_by'].initial = user

    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        term = cleaned_data.get('term')
        academic_year = cleaned_data.get('academic_year')
        if student and term and academic_year:
            class_level = student.application.class_applying
            required_fees = FeeStructure.objects.filter(
                Q(class_level=class_level) | Q(class_level__isnull=True),
                term=term,
                academic_year=academic_year
            )
            accounts = StudentAccount.objects.filter(student=student, fee__in=required_fees)
            total_fees = required_fees.aggregate(total=Sum('amount'))['total'] or 0
            total_paid = accounts.aggregate(total=Sum('amount_paid'))['total'] or 0
            payment_percentage = (total_paid / total_fees * 100) if total_fees > 0 else 0
            if payment_percentage < 40:
                raise forms.ValidationError("Student has not paid at least 40% of total fees for this term.")
        return cleaned_data

class StudentPassForm(forms.ModelForm):
    class Meta:
        model = StudentPass
        fields = ['student', 'term', 'academic_year', 'is_valid', 'issued_by', 'percentage_cleared']
        widgets = {
            'student': forms.HiddenInput(),
            'term': forms.Select(attrs={'class': 'form-select'}),
            'academic_year': forms.NumberInput(attrs={'class': 'form-control'}),
            'is_valid': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'issued_by': forms.HiddenInput(),
            'percentage_cleared': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.fields['issued_by'].queryset = User.objects.filter(groups__name='Bursar')
        self.fields['issued_by'].required = False
        if user and user.groups.filter(name='Bursar').exists():
            self.fields['issued_by'].initial = user

    def clean(self):
        cleaned_data = super().clean()
        student = cleaned_data.get('student')
        term = cleaned_data.get('term')
        academic_year = cleaned_data.get('academic_year')
        percentage_cleared = cleaned_data.get('percentage_cleared')
        if student and term and academic_year:
            class_level = student.application.class_applying
            required_fees = FeeStructure.objects.filter(
                Q(class_level=class_level) | Q(class_level__isnull=True),
                term=term,
                academic_year=academic_year
            )
            accounts = StudentAccount.objects.filter(student=student, fee__in=required_fees)
            total_fees = required_fees.aggregate(total=Sum('amount'))['total'] or 0
            total_paid = accounts.aggregate(total=Sum('amount_paid'))['total'] or 0
            actual_percentage = (total_paid / total_fees * 100) if total_fees > 0 else 0
            if percentage_cleared < 40:
                raise forms.ValidationError("Percentage cleared must be at least 40%.")
            if abs(percentage_cleared - actual_percentage) > 0.01:
                raise forms.ValidationError("Percentage cleared does not match actual payment status.")
        return cleaned_data