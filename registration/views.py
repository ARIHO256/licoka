from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import CreateView, ListView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Student, Class, Permit, StudentRegistration
from .forms import StudentRegistrationForm, ClassAssignmentForm
from admissions.models import StudentApplication, Subject as AdmissionSubject
from django.contrib.auth.decorators import login_required, permission_required
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from django.template.loader import render_to_string

class StudentRegistrationCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = StudentRegistration
    form_class = StudentRegistrationForm
    template_name = 'registration/student_form.html'
    success_url = reverse_lazy('registration:student_list')
    permission_required = 'registration.add_studentregistration'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['approved_applications'] = StudentApplication.objects.filter(status='approved')
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        registration = form.save()
        # Create or update permit
        permit, created = Permit.objects.get_or_create(registration=registration)
        if not created:
            permit.save()  # Update permit details
        messages.success(self.request, f"Student {registration.student} registered successfully for {registration.get_term_display()}. Permit: {permit.permit_number}")
        return redirect('registration:print_permit', permit_id=permit.id)

class StudentRegistrationListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = StudentRegistration
    template_name = 'registration/student_list.html'
    context_object_name = 'registrations'
    permission_required = 'registration.view_studentregistration'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Class Teacher').exists():
            return StudentRegistration.objects.filter(current_class__class_teacher=user)
        elif user.groups.filter(name__in=['Headteacher', 'DOS', 'Principal', 'System Admin']).exists():
            return StudentRegistration.objects.all()
        return StudentRegistration.objects.none()

class StudentRegistrationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = StudentRegistration
    form_class = StudentRegistrationForm
    template_name = 'registration/student_update.html'
    success_url = reverse_lazy('registration:student_list')
    permission_required = 'registration.change_studentregistration'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['approved_applications'] = StudentApplication.objects.filter(status='approved')
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        registration = form.save()
        # Update permit
        permit, created = Permit.objects.get_or_create(registration=registration)
        permit.save()  # Update permit details
        messages.success(self.request, f"Registration for {registration.student} updated successfully. Permit: {permit.permit_number}")
        return super().form_valid(form)

@login_required
@permission_required('registration.change_class', raise_exception=True)
def class_assignment(request, class_id=None):
    class_obj = get_object_or_404(Class, id=class_id) if class_id else None
    if request.method == 'POST':
        form = ClassAssignmentForm(request.POST, instance=class_obj)
        if form.is_valid():
            form.save()
            messages.success(request, f"Class {'updated' if class_obj else 'created'} successfully.")
            return redirect('registration:class_list')
    else:
        form = ClassAssignmentForm(instance=class_obj)
    return render(request, 'registration/class_assignment.html', {
        'form': form,
        'class_obj': class_obj,
    })

@login_required
@permission_required('registration.delete_class', raise_exception=True)
def class_delete(request, class_id):
    class_obj = get_object_or_404(Class, id=class_id)
    if request.method == 'POST':
        if StudentRegistration.objects.filter(current_class=class_obj).exists():
            messages.error(request, f"Cannot delete {class_obj} because students are registered in it.")
            return redirect('registration:class_list')
        class_obj.delete()
        messages.success(request, f"Class {class_obj} deleted successfully.")
        return redirect('registration:class_list')
    return render(request, 'registration/class_delete_confirm.html', {'class_obj': class_obj})

class ClassListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Class
    template_name = 'registration/class_list.html'
    context_object_name = 'classes'
    permission_required = 'registration.view_class'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Class Teacher').exists():
            return Class.objects.filter(class_teacher=user)
        elif user.groups.filter(name__in=['Headteacher', 'DOS', 'Principal', 'System Admin']).exists():
            return Class.objects.all()
        return Class.objects.none()

@login_required
@permission_required('registration.view_studentregistration', raise_exception=True)
def search_applications(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'applications': []})

    try:
        applications = StudentApplication.objects.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(admission_number__icontains=query),
            status='approved'
        )[:10]

        results = [{
            'id': app.id,
            'student_id': Student.objects.filter(application=app).first().id if Student.objects.filter(application=app).exists() else None,
            'first_name': app.first_name,
            'last_name': app.last_name,
            'admission_number': app.admission_number,
            'class_applying': app.get_class_applying_display(),
            'level': app.level,
        } for app in applications]

        return JsonResponse({'applications': results})
    except Exception as e:
        return JsonResponse({'applications': [], 'message': str(e)}, status=500)

@login_required
@permission_required('registration.add_studentregistration', raise_exception=True)
def print_permit(request, permit_id):
    permit = get_object_or_404(Permit, id=permit_id)
    registration = permit.registration
    student = registration.student
    application = student.application
    subjects = registration.subjects.all()  # Optional subjects
    class_teacher = registration.current_class.class_teacher if registration.current_class else None
    
    # Fetch compulsory subjects from admissions
    compulsory_subjects = AdmissionSubject.objects.filter(
        level=application.level,
        is_compulsory=True
    )

    context = {
        'permit': permit,
        'registration': registration,
        'student': student,
        'application': application,
        'subjects': subjects,  # registration.Subject (optional)
        'compulsory_subjects': compulsory_subjects,  # admissions.Subject (compulsory)
        'class_teacher': class_teacher,
    }
    html = render_to_string('registration/permit_print.html', context)
    return HttpResponse(html)