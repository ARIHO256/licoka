from django.urls import path
from .views import (
    ApplicationCreateView, ApplicationListView, ApplicationDetailView, ApplicationUpdateView,
    application_success, get_classes, get_subjects, subject_assignment, SubjectListView,
    application_approve, application_reject, application_details
)

app_name = 'admissions'
urlpatterns = [
    path('apply/', ApplicationCreateView.as_view(), name='application_create'),
    path('list/', ApplicationListView.as_view(), name='application_list'),
    path('detail/<int:pk>/', ApplicationDetailView.as_view(), name='application_detail'),
    path('update/<int:pk>/', ApplicationUpdateView.as_view(), name='application_update'),
    path('success/', application_success, name='application_success'),
    path('get_classes/', get_classes, name='get_classes'),
    path('get_subjects/', get_subjects, name='get_subjects'),
    path('subjects/assign/', subject_assignment, name='subject_assignment'),
    path('subjects/assign/<int:subject_id>/', subject_assignment, name='subject_assignment_edit'),
    path('subjects/', SubjectListView.as_view(), name='subject_list'),
    path('approve/<int:pk>/', application_approve, name='application_approve'),
    path('reject/<int:pk>/', application_reject, name='application_reject'),
    path('details/<int:pk>/', application_details, name='application_details'),
]