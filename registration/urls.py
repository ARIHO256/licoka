from django.urls import path
from .views import (
    StudentRegistrationCreateView, StudentRegistrationListView, StudentRegistrationUpdateView,
    class_assignment, class_delete, ClassListView, search_applications, print_permit
)

app_name = 'registration'
urlpatterns = [
    path('student/add/', StudentRegistrationCreateView.as_view(), name='student_create'),
    path('student/list/', StudentRegistrationListView.as_view(), name='student_list'),
    path('student/update/<int:pk>/', StudentRegistrationUpdateView.as_view(), name='student_update'),
    path('class/assign/', class_assignment, name='class_assignment'),
    path('class/assign/<int:class_id>/', class_assignment, name='class_assignment_edit'),
    path('class/delete/<int:class_id>/', class_delete, name='class_delete'),
    path('class/list/', ClassListView.as_view(), name='class_list'),
    path('search-applications/', search_applications, name='search_applications'),
    path('permit/<int:permit_id>/print/', print_permit, name='print_permit'),
]