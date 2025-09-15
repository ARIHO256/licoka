import logging
from django.shortcuts import render, redirect
from django.views.generic import CreateView, ListView, DetailView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST
from django.contrib.auth.decorators import login_required, permission_required
from registration.models import Student

try:
    from .models import StudentApplication, ParentDetail, StudentSubject, Subject, ALevelCombination
    from .forms import ApplicationForm, ParentDetailFormSet, ApplicationApprovalForm, SubjectAssignmentForm
except ImportError as e:
    logging.error("Import error in views.py: %s", str(e))
    raise

logger = logging.getLogger(__name__)

class ApplicationCreateView(CreateView):
    model = StudentApplication
    form_class = ApplicationForm
    template_name = 'admissions/application_form.html'
    success_url = reverse_lazy('admissions:application_create')

    def get_context_data(self, **kwargs):
        data = super().get_context_data(**kwargs)
        if self.request.POST:
            data['parent_formset'] = ParentDetailFormSet(self.request.POST, self.request.FILES)
        else:
            data['parent_formset'] = ParentDetailFormSet()
        return data

    def form_valid(self, form):
        context = self.get_context_data()
        parent_formset = context['parent_formset']
        logger.debug("Student form cleaned data: %s", form.cleaned_data)
        logger.debug("Raw POST data: %s", self.request.POST)
        if parent_formset.is_valid():
            valid_form_data = [
                {k: v for k, v in f.cleaned_data.items() if k != 'DELETE'}
                for f in parent_formset.forms
                if f.is_valid() and not f.cleaned_data.get('DELETE', False)
            ]
            logger.debug("Parent formset cleaned data: %s", valid_form_data)
            self.object = form.save(commit=False)
            self.object.save()
            parent_formset.instance = self.object
            parent_formset.save()
            saved_parents = ParentDetail.objects.filter(application=self.object)
            logger.debug("Saved parent details for application %s: %s", self.object.pk, [
                {'parent_first_name': p.parent_first_name, 'parent_last_name': p.parent_last_name, 'relation': p.relation}
                for p in saved_parents
            ])

            level = self.object.level
            if level == 'O':
                compulsory_subjects = Subject.objects.filter(level='O', is_compulsory=True)
                for subject in compulsory_subjects:
                    StudentSubject.objects.get_or_create(application=self.object, subject=subject)
                optional_subjects = form.cleaned_data.get('optional_subjects', [])
                for subject in optional_subjects:
                    StudentSubject.objects.get_or_create(application=self.object, subject=subject)
            elif level == 'A':
                combination = form.cleaned_data.get('combination')
                if combination:
                    self.object.combination = combination
                    self.object.save()
                    for subject in combination.subjects.all():
                        StudentSubject.objects.get_or_create(application=self.object, subject=subject)

            messages.success(self.request, "Application submitted successfully.")
            return super().form_valid(form)
        else:
            logger.debug("Parent formset errors: %s", parent_formset.errors)
            logger.debug("Parent formset non-form errors: %s", parent_formset.non_form_errors())
            return self.form_invalid(form)

    def form_invalid(self, form):
        logger.debug("Student form errors: %s", form.errors)
        logger.debug("Parent formset errors: %s", self.get_context_data()['parent_formset'].errors)
        return super().form_invalid(form)

class ApplicationListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = StudentApplication
    template_name = 'admissions/application_list.html'
    context_object_name = 'applications'
    permission_required = 'admissions.view_studentapplication'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name__in=['Headteacher', 'DOS', 'Principal', 'System Admin']).exists():
            return StudentApplication.objects.all()
        return StudentApplication.objects.none()

class ApplicationDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = StudentApplication
    template_name = 'admissions/application_detail.html'
    permission_required = 'admissions.view_studentapplication'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['parents'] = self.object.parent_details.all()
        logger.debug("Parents in context for application %s: %s", self.object.pk, [
            {'parent_first_name': p.parent_first_name, 'parent_last_name': p.parent_last_name, 'relation': p.relation}
            for p in context['parents']
        ])
        return context

class ApplicationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = StudentApplication
    form_class = ApplicationApprovalForm
    template_name = 'admissions/application_update.html'
    success_url = reverse_lazy('admissions:application_list')
    permission_required = 'admissions.change_studentapplication'

    def form_valid(self, form):
        if form.cleaned_data['status'] == 'approved':
            form.instance.approved_by = self.request.user
            form.instance.rejected_by = None
            if not form.instance.admission_number:
                form.instance.admission_number = form.instance.generate_admission_number()
                try:
                    if not hasattr(form.instance, 'student'):
                        Student.objects.create(application=form.instance)
                except Exception as e:
                    logger.error("Error creating Student for application %s: %s", form.instance.pk, str(e))
                    messages.error(self.request, f"Failed to create student record: {str(e)}")
                    return self.form_invalid(form)
        elif form.cleaned_data['status'] == 'rejected':
            form.instance.rejected_by = self.request.user
            form.instance.approved_by = None
            form.instance.admission_number = None
        messages.success(self.request, f"Application status updated for {self.object}.")
        return super().form_valid(form)

@login_required
@permission_required('admissions.change_studentapplication', raise_exception=True)
@require_POST
def application_approve(request, pk):
    try:
        application = StudentApplication.objects.get(pk=pk, status='pending')
        application.status = 'approved'
        application.approved_by = request.user
        application.rejected_by = None
        if not application.admission_number:
            application.admission_number = application.generate_admission_number()
        application.save()
        if not hasattr(application, 'student'):
            Student.objects.create(application=application)
        return JsonResponse({
            'success': True,
            'message': f'Application for {application} approved and assigned admission number {application.admission_number}.'
        })
    except StudentApplication.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Application not found or already processed.'
        }, status=404)
    except Exception as e:
        logger.error("Error in application_approve for pk %s: %s", pk, str(e))
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)

@login_required
@permission_required('admissions.change_studentapplication', raise_exception=True)
@require_POST
def application_reject(request, pk):
    try:
        application = StudentApplication.objects.get(pk=pk, status='pending')
        application.status = 'rejected'
        application.rejected_by = request.user
        application.approved_by = None
        application.admission_number = None
        application.save()
        return JsonResponse({
            'success': True,
            'message': f'Application for {application} rejected.'
        })
    except StudentApplication.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Application not found or already processed.'
        }, status=404)
    except Exception as e:
        logger.error("Error in application_reject for pk %s: %s", pk, str(e))
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)

@login_required
@permission_required('admissions.view_studentapplication', raise_exception=True)
@require_GET
def application_details(request, pk):
    try:
        application = StudentApplication.objects.get(pk=pk)
        parents = application.parent_details.all()
        subjects = application.selected_subjects.all().select_related('subject')
        logger.debug("Parents in JSON response for application %s: %s", pk, [
            {'parent_first_name': p.parent_first_name, 'parent_last_name': p.parent_last_name, 'relation': p.relation}
            for p in parents
        ])

        personal_details = {
            'first_name': application.first_name,
            'last_name': application.last_name,
            'date_of_birth': application.date_of_birth.strftime('%Y-%m-%d'),
            'gender_display': application.get_gender_display(),
            'level': application.level,
            'level_display': application.get_level_display(),
            'class_applying_display': application.get_class_applying_display(),
            'former_school': application.former_school,
            'place_of_residence': application.place_of_residence,
            'place_of_origin': application.place_of_origin,
            'district': application.district,
            'county': application.county,
            'sub_county': application.sub_county,
            'village': application.village,
            'chronic_disease': application.chronic_disease,
            'status_display': application.get_status_display(),
            'admission_number': application.admission_number,
            'created_at': application.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'approved_by': application.approved_by.username if application.approved_by else None,
            'rejected_by': application.rejected_by.username if application.rejected_by else None,
        }

        parent_details = [
            {
                'parent_first_name': parent.parent_first_name,
                'parent_last_name': parent.parent_last_name,
                'relation': parent.get_relation_display(),
                'contact_number': parent.contact_number,
                'occupation': parent.occupation,
                'email': parent.email,
            } for parent in parents
        ]

        subject_details = [
            {
                'name': subject.subject.name,
                'is_compulsory': subject.subject.is_compulsory,
            } for subject in subjects
        ]

        combination_details = {
            'name': application.combination.name if application.combination else None,
            'subjects': [subject.name for subject in application.combination.subjects.all()] if application.combination else [],
        }

        response = {
            'success': True,
            'personal': personal_details,
            'parents': parent_details,
            'subjects': subject_details,
            'combination': combination_details,
        }
        logger.debug("Full JSON response for application %s: %s", pk, response)
        return JsonResponse(response)
    except StudentApplication.DoesNotExist:
        logger.error("Application not found for pk %s", pk)
        return JsonResponse({
            'success': False,
            'message': 'Application not found.'
        }, status=404)
    except Exception as e:
        logger.error("Error in application_details for pk %s: %s", pk, str(e))
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=500)

@login_required
@permission_required('admissions.change_subject', raise_exception=True)
def subject_assignment(request, subject_id=None):
    if subject_id:
        subject = Subject.objects.get(id=subject_id)
    else:
        subject = None
    if request.method == 'POST':
        form = SubjectAssignmentForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, f"Subject {'updated' if subject else 'created'} successfully.")
            return redirect('admissions:subject_list')
    else:
        form = SubjectAssignmentForm(instance=subject)
    return render(request, 'admissions/subject_assignment.html', {'form': form})

class SubjectListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Subject
    template_name = 'admissions/subject_list.html'
    context_object_name = 'subjects'
    permission_required = 'admissions.view_subject'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='Teacher').exists():
            return Subject.objects.filter(teacher=user)
        elif user.groups.filter(name__in=['DOS', 'Principal', 'System Admin']).exists():
            return Subject.objects.all()
        return Subject.objects.none()

def application_success(request):
    return render(request, 'admissions/application_success.html')

@require_GET
def get_classes(request):
    level = request.GET.get('level')
    class_choices = StudentApplication.CLASS_CHOICES
    if level == 'O':
        classes = [c for c in class_choices if c[0] in ['S1', 'S2', 'S3', 'S4']]
    else:
        classes = [c for c in class_choices if c[0] in ['S5', 'S6']]
    return JsonResponse({'classes': classes})

@require_GET
def get_subjects(request):
    level = request.GET.get('level')
    if level == 'O':
        subjects = Subject.objects.filter(level='O', is_compulsory=False).values('id', 'name')
        return JsonResponse({'subjects': list(subjects)})
    elif level == 'A':
        combinations = ALevelCombination.objects.values('id', 'name')
        return JsonResponse({'combinations': list(combinations)})
    return JsonResponse({'subjects': [], 'combinations': []})