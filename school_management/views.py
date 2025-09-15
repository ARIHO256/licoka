# school_management/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from admissions.models import StudentApplication
from assessments.models import Exam
from financials.models import StudentAccount
from boarding.models import BoardingApproval
from django.utils import timezone
from django.contrib.auth.models import User, Group
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from school_management.forms import CustomUserCreationForm  # Import the form

def login_view(request):
    if request.user.is_authenticated:
        return redirect('school_management:dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('school_management:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'school_management/login.html')

@login_required
def dashboard_view(request):
    user = request.user
    context = {
        'pending_applications': StudentApplication.objects.filter(status='pending').count() if user.groups.filter(name__in=['Headteacher', 'DOS', 'Principal', 'System Admin']).exists() else 0,
        'upcoming_exams': Exam.objects.filter(exam_date__gte=timezone.now()).count() if user.groups.filter(name__in=['DOS', 'Principal', 'System Admin']).exists() else 0,
        'outstanding_accounts': StudentAccount.objects.filter(cleared=False).count() if user.groups.filter(name__in=['Bursar', 'Principal', 'System Admin']).exists() else 0,
        'pending_boarding_approvals': BoardingApproval.objects.filter(approved=False).count() if user.groups.filter(name__in=['Warden', 'Headteacher', 'Principal', 'System Admin']).exists() else 0,
        'is_system_admin': user.groups.filter(name='System Admin').exists(),
        'is_principal': user.groups.filter(name='Principal').exists(),
        'is_headteacher': user.groups.filter(name='Headteacher').exists(),
        'is_dos': user.groups.filter(name='DOS').exists(),
        'is_bursar': user.groups.filter(name='Bursar').exists(),
        'is_class_teacher': user.groups.filter(name='Class Teacher').exists(),
        'is_teacher': user.groups.filter(name='Teacher').exists(),
        'is_warden': user.groups.filter(name='Warden').exists(),
    }
    return render(request, 'school_management/dashboard.html', context)

@login_required
def logout_view(request):
    logout(request)
    return redirect('school_management:login')

class UserCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = User
    form_class = CustomUserCreationForm
    template_name = 'school_management/user_form.html'
    success_url = reverse_lazy('school_management:user_list')
    permission_required = 'auth.add_user'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        user = self.request.user
        if user.groups.filter(name='System Admin').exists():
            kwargs['group_queryset'] = Group.objects.all()
        elif user.groups.filter(name='Principal').exists():
            kwargs['group_queryset'] = Group.objects.filter(name='Headteacher')
        elif user.groups.filter(name='Headteacher').exists():
            kwargs['group_queryset'] = Group.objects.filter(name__in=['DOS', 'Class Teacher', 'Teacher', 'Warden'])
        else:
            kwargs['group_queryset'] = Group.objects.none()
        return kwargs

    def form_valid(self, form):
        user = self.request.user
        allowed_groups = []
        if user.groups.filter(name='System Admin').exists():
            allowed_groups = Group.objects.all()
        elif user.groups.filter(name='Principal').exists():
            allowed_groups = Group.objects.filter(name='Headteacher')
        elif user.groups.filter(name='Headteacher').exists():
            allowed_groups = Group.objects.filter(name__in=['DOS', 'Class Teacher', 'Teacher', 'Warden'])
        if form.cleaned_data['group'] in allowed_groups:
            messages.success(self.request, f"User {form.instance.username} created successfully.")
            return super().form_valid(form)
        messages.error(self.request, "Invalid group selection.")
        return self.form_invalid(form)

class UserListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = User
    template_name = 'school_management/user_list.html'
    context_object_name = 'users'
    permission_required = 'auth.view_user'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name='System Admin').exists():
            return User.objects.all()
        elif user.groups.filter(name='Principal').exists():
            return User.objects.filter(groups__name='Headteacher')
        elif user.groups.filter(name='Headteacher').exists():
            return User.objects.filter(groups__name__in=['DOS', 'Class Teacher', 'Teacher', 'Warden'])
        return User.objects.none()

class UserDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = User
    template_name = 'school_management/user_confirm_delete.html'
    success_url = reverse_lazy('school_management:user_list')
    permission_required = 'auth.delete_user'

    def delete(self, request, *args, **kwargs):
        user = self.request.user
        user_to_delete = self.get_object()
        allowed_groups = []
        if user.groups.filter(name='System Admin').exists():
            allowed_groups = Group.objects.all()
        elif user.groups.filter(name='Principal').exists():
            allowed_groups = Group.objects.filter(name='Headteacher')
        elif user.groups.filter(name='Headteacher').exists():
            allowed_groups = Group.objects.filter(name__in=['DOS', 'Class Teacher', 'Teacher', 'Warden'])
        if any(user_to_delete.groups.filter(name=group.name) for group in allowed_groups):
            messages.success(request, f"User {user_to_delete.username} deleted successfully.")
            return super().delete(request, *args, **kwargs)
        messages.error(request, "You do not have permission to delete this user.")
        return redirect('school_management:user_list')