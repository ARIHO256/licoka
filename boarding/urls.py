# F:\lck_project\licoka\boarding\urls.py
from django.urls import path
from .views import BoardingApprovalListView, approve_boarding

app_name = 'boarding'
urlpatterns = [
    path('approvals/', BoardingApprovalListView.as_view(), name='approval_list'),
    path('approve/<int:student_id>/', approve_boarding, name='approve_boarding'),
]