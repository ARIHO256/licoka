# F:\lck_project\licoka\boarding\views.py
from django.shortcuts import render, redirect
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import BoardingApproval
from .forms import BoardingApprovalForm
from registration.models import Student
from django.contrib.auth.decorators import login_required, permission_required
from django.utils import timezone

class BoardingApprovalListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = BoardingApproval
    template_name = 'boarding/approval_list.html'
    context_object_name = 'approvals'
    permission_required = 'boarding.view_boardingapproval'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name__in=['Warden', 'Headteacher', 'Principal', 'System Admin']).exists():
            return BoardingApproval.objects.all()
        return BoardingApproval.objects.none()

@login_required
@permission_required('boarding.change_boardingapproval', raise_exception=True)
def approve_boarding(request, student_id):
    student = Student.objects.get(id=student_id)
    approval, created = BoardingApproval.objects.get_or_create(student=student)
    if request.method == 'POST':
        form = BoardingApprovalForm(request.POST, instance=approval, user=request.user)
        if form.is_valid():
            approval = form.save(commit=False)
            approval.approval_date = timezone.now()
            approval.save()
            student.boarding_approval = approval.approved
            student.save()
            messages.success(request, f"Boarding approval updated for {student}.")
            return redirect('boarding:approval_list')
    else:
        form = BoardingApprovalForm(instance=approval, user=request.user)
    return render(request, 'boarding/approve_boarding.html', {'form': form, 'student': student})