from django.urls import path
from .views import (
    StudentAccountListView, StudentAccountCreateView, StudentAccountUpdateView,
    FeeStructureCreateView, issue_clearance_card, ClearanceCardListView,
    search_students, student_details, MealCardListView, issue_meal_card,
    print_meal_card, StudentPassListView, issue_student_pass, print_student_pass
)

app_name = 'financials'
urlpatterns = [
    path('accounts/', StudentAccountListView.as_view(), name='account_list'),
    path('account/add/', StudentAccountCreateView.as_view(), name='account_create'),
    path('account/update/<int:pk>/', StudentAccountUpdateView.as_view(), name='account_update'),
    path('fee/add/', FeeStructureCreateView.as_view(), name='fee_create'),
    path('clearance/<int:student_id>/', issue_clearance_card, name='issue_clearance_card'),
    path('clearance/list/', ClearanceCardListView.as_view(), name='clearance_card_list'),
    path('meal-card/list/', MealCardListView.as_view(), name='meal_card_list'),
    path('meal-card/issue/<int:student_id>/', issue_meal_card, name='issue_meal_card'),
    path('meal-card/print/<int:meal_card_id>/', print_meal_card, name='print_meal_card'),
    path('student-pass/list/', StudentPassListView.as_view(), name='student_pass_list'),
    path('student-pass/issue/<int:student_id>/', issue_student_pass, name='issue_student_pass'),
    path('student-pass/print/<int:pass_id>/', print_student_pass, name='print_student_pass'),
    path('search-students/', search_students, name='search_students'),
    path('student-details/<int:student_id>/', student_details, name='student_details'),
]