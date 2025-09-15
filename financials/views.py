from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import StudentAccount, FeeStructure, ClearanceCard, MealCard, StudentPass
from .forms import StudentAccountForm, FeeStructureForm, ClearanceCardForm, MealCardForm, StudentPassForm
from registration.models import Student
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Q, Sum
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_GET
from admissions.models import StudentApplication, ParentDetail
from django.utils import timezone
from django.template.loader import render_to_string

class StudentAccountListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = StudentAccount
    template_name = 'financials/account_list.html'
    context_object_name = 'accounts'
    permission_required = 'financials.view_studentaccount'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name__in=['Bursar', 'Principal', 'System Admin']).exists():
            return StudentAccount.objects.all()
        return StudentAccount.objects.none()

class StudentAccountCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = StudentAccount
    form_class = StudentAccountForm
    template_name = 'financials/account_form.html'
    success_url = reverse_lazy('financials:account_list')
    permission_required = 'financials.add_studentaccount'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        return kwargs

    def form_valid(self, form):
        account = form.save(commit=False)
        account.updated_by = self.request.user
        if not account.payment_date:
            account.payment_date = timezone.now()
        try:
            account.save()
            messages.success(self.request, f"Payment of UGX {account.amount_paid} for {account.student} processed. Receipt: {account.receipt_number}")
            return super().form_valid(form)
        except ValueError as e:
            messages.error(self.request, f"Error processing payment: {str(e)}")
            return self.form_invalid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Please correct the errors below.")
        return self.render_to_response(self.get_context_data(form=form))

class StudentAccountUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = StudentAccount
    form_class = StudentAccountForm
    template_name = 'financials/account_update.html'
    success_url = reverse_lazy('financials:account_list')
    permission_required = 'financials.change_studentaccount'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        return kwargs

    def form_valid(self, form):
        account = form.save(commit=False)
        account.updated_by = self.request.user
        try:
            account.save()
            messages.success(self.request, f"Account for {account.student} updated.")
            return super().form_valid(form)
        except ValueError as e:
            messages.error(self.request, f"Error updating account: {str(e)}")
            return self.form_invalid(form)

class FeeStructureCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = FeeStructure
    form_class = FeeStructureForm
    template_name = 'financials/fee_structure_form.html'
    success_url = reverse_lazy('financials:account_list')
    permission_required = 'financials.add_feestructure'

    def form_valid(self, form):
        messages.success(self.request, f"Fee structure {form.instance.name} added.")
        return super().form_valid(form)

@login_required
@permission_required('financials.add_clearancecard', raise_exception=True)
def issue_clearance_card(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    latest_registration = student.registrations.order_by('-registered_at').first()
    term = latest_registration.term if latest_registration else '1'
    academic_year = student.application.created_at.year
    clearance_card, created = ClearanceCard.objects.get_or_create(
        student=student,
        term=term,
        academic_year=academic_year
    )
    if request.method == 'POST':
        form = ClearanceCardForm(request.POST, instance=clearance_card, user=request.user)
        if form.is_valid():
            clearance_card = form.save()
            student.financial_clearance = clearance_card.cleared
            student.save()
            messages.success(request, f"Clearance card issued for {student}.")
            return redirect('financials:clearance_card_list')
    else:
        form = ClearanceCardForm(instance=clearance_card, user=request.user)
    return render(request, 'financials/clearance_card_form.html', {'form': form, 'student': student})

class ClearanceCardListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = ClearanceCard
    template_name = 'financials/clearance_card_list.html'
    context_object_name = 'clearance_cards'
    permission_required = 'financials.view_clearancecard'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name__in=['Bursar', 'Principal', 'System Admin']).exists():
            return ClearanceCard.objects.all()
        return ClearanceCard.objects.none()

class MealCardListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = MealCard
    template_name = 'financials/meal_card_list.html'
    context_object_name = 'meal_cards'
    permission_required = 'financials.view_mealcard'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name__in=['Bursar', 'Principal', 'System Admin']).exists():
            return MealCard.objects.all()
        return MealCard.objects.none()

@login_required
@permission_required('financials.add_mealcard', raise_exception=True)
def issue_meal_card(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    latest_registration = student.registrations.order_by('-registered_at').first()
    term = latest_registration.term if latest_registration else '1'
    academic_year = student.application.created_at.year
    meal_card, created = MealCard.objects.get_or_create(
        student=student,
        term=term,
        academic_year=academic_year,
        defaults={
            'issued_by': request.user,
            'issued_date': timezone.now(),
            'is_valid': True,
        }
    )
    if request.method == 'POST':
        form = MealCardForm(request.POST, instance=meal_card, user=request.user)
        if form.is_valid():
            meal_card = form.save()
            messages.success(request, f"Meal card issued for {student}.")
            return redirect('financials:meal_card_list')
    else:
        form = MealCardForm(instance=meal_card, user=request.user)
    return render(request, 'financials/meal_card_form.html', {'form': form, 'student': student})

@login_required
@permission_required('financials.view_mealcard', raise_exception=True)
def print_meal_card(request, meal_card_id):
    meal_card = get_object_or_404(MealCard, id=meal_card_id)
    student = meal_card.student
    application = student.application
    latest_registration = student.registrations.order_by('-registered_at').first()
    class_level = application.class_applying
    level = application.level
    stream = latest_registration.current_class.stream if latest_registration and latest_registration.current_class else 'N/A'

    context = {
        'meal_card': meal_card,
        'student': student,
        'application': application,
        'class_level': class_level,
        'level': level,
        'stream': stream,
        'days': range(1, 32),  # 1 to 31 for days
    }
    html = render_to_string('financials/meal_card_print.html', context)
    return HttpResponse(html)

class StudentPassListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = StudentPass
    template_name = 'financials/student_pass_list.html'
    context_object_name = 'student_passes'
    permission_required = 'financials.view_studentpass'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name__in=['Bursar', 'Principal', 'System Admin']).exists():
            return StudentPass.objects.all()
        return StudentPass.objects.none()

@login_required
@permission_required('financials.add_studentpass', raise_exception=True)
def issue_student_pass(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    latest_registration = student.registrations.order_by('-registered_at').first()
    term = latest_registration.term if latest_registration else '1'
    academic_year = student.application.created_at.year
    class_level = student.application.class_applying

    # Calculate current payment percentage
    required_fees = FeeStructure.objects.filter(
        Q(class_level=class_level) | Q(class_level__isnull=True),
        term=term,
        academic_year=academic_year
    )
    accounts = StudentAccount.objects.filter(student=student, fee__in=required_fees)
    total_fees = required_fees.aggregate(total=Sum('amount'))['total'] or 0
    total_paid = accounts.aggregate(total=Sum('amount_paid'))['total'] or 0
    payment_percentage = (total_paid / total_fees * 100) if total_fees > 0 else 0

    student_pass, created = StudentPass.objects.get_or_create(
        student=student,
        term=term,
        academic_year=academic_year,
        defaults={
            'issued_by': request.user,
            'issued_date': timezone.now(),
            'is_valid': True,
            'percentage_cleared': round(payment_percentage, 2),
        }
    )

    if request.method == 'POST':
        form = StudentPassForm(request.POST, instance=student_pass, user=request.user)
        if form.is_valid():
            student_pass = form.save()
            messages.success(request, f"Student pass issued for {student}.")
            return redirect('financials:student_pass_list')
    else:
        form = StudentPassForm(instance=student_pass, user=request.user)
        form.fields['percentage_cleared'].initial = round(payment_percentage, 2)

    return render(request, 'financials/student_pass_form.html', {'form': form, 'student': student})

@login_required
@permission_required('financials.view_studentpass', raise_exception=True)
def print_student_pass(request, pass_id):
    student_pass = get_object_or_404(StudentPass, id=pass_id)
    student = student_pass.student
    application = student.application
    latest_registration = student.registrations.order_by('-registered_at').first()
    class_level = application.class_applying
    level = application.level
    stream = latest_registration.current_class.stream if latest_registration and latest_registration.current_class else 'N/A'

    context = {
        'student_pass': student_pass,
        'student': student,
        'application': application,
        'class_level': class_level,
        'level': level,
        'stream': stream,
    }
    html = render_to_string('financials/student_pass_print.html', context)
    return HttpResponse(html)

@login_required
@permission_required('financials.view_studentaccount', raise_exception=True)
@require_GET
def search_students(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'students': []})

    try:
        students = Student.objects.filter(
            Q(application__first_name__icontains=query) |
            Q(application__last_name__icontains=query) |
            Q(application__admission_number__icontains=query)
        ).select_related('application')[:10]

        results = [{
            'id': student.id,
            'first_name': student.application.first_name,
            'last_name': student.application.last_name,
            'admission_number': student.application.admission_number,
        } for student in students]

        return JsonResponse({'students': results})
    except Exception as e:
        return JsonResponse({'students': [], 'message': str(e)}, status=500)

@login_required
@permission_required('financials.view_studentaccount', raise_exception=True)
@require_GET
def student_details(request, student_id):
    try:
        student = Student.objects.get(id=student_id)
        application = student.application
        parent = ParentDetail.objects.filter(application=application).first()
        class_level = application.class_applying
        latest_registration = student.registrations.order_by('-registered_at').first()
        term = latest_registration.term if latest_registration else '1'
        academic_year = application.created_at.year

        fees = FeeStructure.objects.filter(
            Q(class_level=class_level) | Q(class_level__isnull=True),
            term=term,
            academic_year=academic_year
        )

        accounts = StudentAccount.objects.filter(student=student, fee__in=fees)
        fee_data = []
        total_fees = 0
        total_paid = 0
        for fee in fees:
            account = accounts.filter(fee=fee).first()
            paid = float(account.amount_paid) if account else 0
            cleared = account.cleared if account else False
            fee_data.append({
                'id': fee.id,
                'name': fee.name,
                'amount': float(fee.amount),
                'is_fixed': fee.is_fixed,
                'paid': paid,
                'cleared': cleared,
            })
            total_fees += float(fee.amount)
            total_paid += paid

        return JsonResponse({
            'success': True,
            'student': {
                'id': student.id,
                'first_name': application.first_name,
                'last_name': application.last_name,
                'admission_number': application.admission_number,
                'class_applying_display': application.get_class_applying_display(),
                'parent_contact': parent.contact_number if parent else None,
                'term': term,
                'academic_year': academic_year,
            },
            'fees': fee_data,
            'totals': {
                'total_fees': total_fees,
                'total_paid': total_paid,
                'balance': total_fees - total_paid,
            },
        })
    except Student.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Student not found.'}, status=404)
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)