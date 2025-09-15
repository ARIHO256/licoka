from django.urls import path
from .views import (
    ExamCreateView,
    ExamListView,
    enter_marks,
    generate_report_card,
    # class_performance,
    report_cards,
    batch_report_cards,
    view_report_card
)

app_name = 'assessments'
urlpatterns = [
    path('exam/add/', ExamCreateView.as_view(), name='exam_add'),
    path('exam/list/', ExamListView.as_view(), name='exam_list'),
    path('marks/<int:exam_id>/', enter_marks, name='enter_marks'),
    path('report/<int:student_id>/<int:exam_id>/', generate_report_card, name='generate_report_card'),
    path('report/<int:student_id>/<int:exam_id>/view/', view_report_card, name='view_report_card'),
    # path('class/<str:class_level>/<int:exam_id>/', class_performance, name='class_performance'),
    path('report-cards/<int:exam_id>/', report_cards, name='report_cards'),
    path('batch-report-cards/<int:exam_id>/', batch_report_cards, name='batch_report_cards'),
]