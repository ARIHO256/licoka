from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import CreateView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Exam, Result, OverallPerformance
from .forms import ExamForm, ResultForm, ResultFormSet
from registration.models import Student, StudentRegistration, Class
from admissions.models import Subject, StudentSubject
from financials.models import StudentPass
from django.http import HttpResponse
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
from django.contrib.auth.decorators import login_required, permission_required
import logging

# Set up logging
logger = logging.getLogger(__name__)

# School Details (you can move these to settings.py or a model if they need to be dynamic)
SCHOOL_NAME = "LIGHT COLLEGE KATIKAMU"
SCHOOL_ADDRESS = "Nansana-Hoima Road, Off Gobero"
SIGNATORIES = {
    'principal': "Mr. Nsubuga Jonah",
    'class_teacher': "Ms. Kajjubi Annet"
}

class ExamCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Exam
    form_class = ExamForm
    template_name = 'assessments/exam_form.html'
    success_url = reverse_lazy('assessments:exam_list')
    permission_required = 'assessments.add_exam'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        exam = form.save()
        logger.debug(f"Exam created: {exam.name}, Class: {exam.class_level}, Term: {exam.term}")
        
        class_streams = Class.objects.filter(level=exam.class_level)
        registrations = StudentRegistration.objects.filter(
            current_class__in=class_streams,
            term=exam.term
        )
        students = Student.objects.filter(
            registrations__in=registrations,
            studentpass__term=exam.term,
            studentpass__is_valid=True
        ).distinct()
        
        created_count = 0
        for student in students:
            for subject in exam.subjects.all():
                if StudentSubject.objects.filter(
                    application=student.application,
                    subject=subject
                ).exists():
                    result, created = Result.objects.get_or_create(
                        student=student,
                        exam=exam,
                        subject=subject,
                        defaults={'marks_obtained': 0, 'entered_by': None}
                    )
                    if created:
                        logger.debug(f"Created Result for {student} - {subject} with marks_obtained=0")
                        created_count += 1
                else:
                    logger.debug(f"Student {student} not enrolled in {subject}")
        
        logger.info(f"Created {created_count} Result objects for exam {exam}")
        messages.success(self.request, f"Exam {exam.name} created successfully with {created_count} results initialized.")
        return super().form_valid(form)

    def form_invalid(self, form):
        logger.error(f"Exam creation failed: {form.errors}")
        messages.error(self.request, "Please correct the errors below.")
        return super().form_invalid(form)

class ExamListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = Exam
    template_name = 'assessments/exam_list.html'
    context_object_name = 'exams'
    permission_required = 'assessments.view_exam'

    def get_queryset(self):
        user = self.request.user
        if user.groups.filter(name__in=['DOS', 'Principal', 'System Admin']).exists():
            return Exam.objects.all()
        elif user.groups.filter(name='Teacher').exists():
            return Exam.objects.filter(subjects__teacher=user).distinct()
        return Exam.objects.none()

@login_required
@permission_required('assessments.change_result', raise_exception=True)
def enter_marks(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    user = request.user
    subjects = exam.subjects.all()
    if user.groups.filter(name='Teacher').exists():
        subjects = subjects.filter(teacher=user)
    
    subject_id = request.GET.get('subject_id')
    selected_subject = None
    if subject_id:
        selected_subject = get_object_or_404(Subject, id=subject_id, id__in=subjects.values('id'))
    
    class_streams = Class.objects.filter(level=exam.class_level)
    registrations = StudentRegistration.objects.filter(
        current_class__in=class_streams,
        term=exam.term
    )
    students = Student.objects.filter(
        registrations__in=registrations,
        studentpass__term=exam.term,
        studentpass__is_valid=True
    ).distinct()
    
    if selected_subject:
        for student in students:
            if StudentSubject.objects.filter(
                application=student.application,
                subject=selected_subject
            ).exists():
                result, created = Result.objects.get_or_create(
                    student=student,
                    exam=exam,
                    subject=selected_subject,
                    defaults={'marks_obtained': 0, 'entered_by': None}
                )
                if created:
                    logger.debug(f"Created Result for {student} - {selected_subject} with marks_obtained=0")
    
    results = Result.objects.filter(
        exam=exam,
        student__in=students
    )
    if selected_subject:
        results = results.filter(subject=selected_subject)
    if user.groups.filter(name='Teacher').exists():
        results = results.filter(subject__teacher=user)
    
    logger.debug(f"Results count: {results.count()}, IDs: {list(results.values_list('id', flat=True))}")
    
    if request.method == 'POST':
        formset = ResultFormSet(request.POST, instance=exam, form_kwargs={'user': user}, queryset=results)
        if formset.is_valid():
            formset.save()
            for student in students:
                overall, created = OverallPerformance.objects.get_or_create(
                    student=student,
                    exam=exam
                )
                overall.save()
            messages.success(request, "Marks updated successfully.")
            return redirect('assessments:exam_list')
        else:
            logger.error(f"Formset errors: {formset.errors}, Non-form errors: {formset.non_form_errors()}")
            messages.error(request, "Please correct the errors in the form.")
    else:
        formset = ResultFormSet(
            instance=exam,
            form_kwargs={'user': user},
            queryset=results
        )
        logger.debug(f"Formset forms: {len(formset.forms)}, Initial data: {[form.initial for form in formset.forms]}")
    
    return render(request, 'assessments/enter_marks.html', {
        'formset': formset,
        'exam': exam,
        'results': results,
        'subjects': subjects,
        'selected_subject': selected_subject
    })

@login_required
@permission_required('assessments.view_overallperformance', raise_exception=True)
def view_report_card(request, student_id, exam_id):
    student = get_object_or_404(Student, id=student_id)
    exam = get_object_or_404(Exam, id=exam_id)
    user = request.user
    
    results = Result.objects.filter(student=student, exam=exam)
    if user.groups.filter(name='Teacher').exists():
        results = results.filter(subject__teacher=user)
    
    overall = OverallPerformance.objects.filter(student=student, exam=exam).first()
    
    if not results.exists() and user.groups.filter(name='Teacher').exists():
        messages.error(request, "You do not have permission to view this student's report card.")
        return redirect('assessments:exam_list')
    
    logger.debug(f"Viewing report card for {student} in exam {exam.id}")
    
    return render(request, 'assessments/view_report_card.html', {
        'student': student,
        'exam': exam,
        'results': results,
        'overall': overall,
        'school_name': SCHOOL_NAME,
        'school_address': SCHOOL_ADDRESS,
        'signatories': SIGNATORIES
    })

@login_required
@permission_required('assessments.view_overallperformance', raise_exception=True)
def generate_report_card(request, student_id, exam_id):
    student = get_object_or_404(Student, id=student_id)
    exam = get_object_or_404(Exam, id=exam_id)
    user = request.user
    
    results = Result.objects.filter(student=student, exam=exam)
    if user.groups.filter(name='Teacher').exists():
        results = results.filter(subject__teacher=user)
    
    if not results.exists() and user.groups.filter(name='Teacher').exists():
        messages.error(request, "You do not have permission to download this student's report card.")
        return redirect('assessments:exam_list')
    
    overall = OverallPerformance.objects.filter(student=student, exam=exam).first()

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []

    # Header
    elements.append(Paragraph(SCHOOL_NAME, styles['Title']))
    elements.append(Paragraph(SCHOOL_ADDRESS, ParagraphStyle(name='Address', parent=styles['Normal'], fontSize=10, alignment=1)))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Student Report Card", styles['Heading2']))
    elements.append(Spacer(1, 12))

    # Student and Exam Details
    details_style = ParagraphStyle(name='Details', parent=styles['Normal'], fontSize=10)
    elements.append(Paragraph(
        f"Student: {student.application.first_name} {student.application.last_name}",
        details_style
    ))
    elements.append(Paragraph(
        f"Admission No: {student.application.admission_number}",
        details_style
    ))
    elements.append(Paragraph(
        f"Exam: {exam.name} - Term {exam.get_term_display()} - {exam.get_class_level_display()}",
        details_style
    ))
    elements.append(Spacer(1, 12))

    # Results Table
    data = [['Subject', 'Marks', 'Grade', 'Comments']]
    for result in results:
        comments = result.comments if result.comments else 'N/A'
        data.append([
            result.subject.name,
            f"{result.marks_obtained}%",
            result.grade,
            comments[:50] + ('...' if len(comments) > 50 else '')
        ])
    table = Table(data)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    # Overall Performance
    if overall:
        elements.append(Paragraph(
            f"Overall: Average Marks: {overall.average_marks:.2f}% - Result: {overall.result}",
            styles['Normal']
        ))
    elements.append(Spacer(1, 36))

    # Signatories
    elements.append(Paragraph("Signatories", styles['Heading3']))
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(
        f"Principal: {SIGNATORIES['principal']} ___________________________",
        details_style
    ))
    elements.append(Paragraph(
        f"Class Teacher: {SIGNATORIES['class_teacher']} ___________________________",
        details_style
    ))
    elements.append(Paragraph(
        f"Date: May 14, 2025",
        details_style
    ))

    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="report_card_{student.application.admission_number}_{exam.id}.pdf"'
    return response

@login_required
@permission_required('assessments.view_overallperformance', raise_exception=True)
def report_cards(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    user = request.user
    
    class_streams = Class.objects.filter(level=exam.class_level)
    registrations = StudentRegistration.objects.filter(
        current_class__in=class_streams,
        term=exam.term
    )
    students = Student.objects.filter(
        registrations__in=registrations,
        studentpass__term=exam.term,
        studentpass__is_valid=True
    ).distinct()
    
    results = Result.objects.filter(exam=exam, student__in=students)
    if user.groups.filter(name='Teacher').exists():
        results = results.filter(subject__teacher=user)
        students = students.filter(result__in=results).distinct()
    
    student_data = []
    for student in students:
        student_results = results.filter(student=student)
        overall = OverallPerformance.objects.filter(student=student, exam=exam).first()
        student_data.append({
            'student': student,
            'results': student_results,
            'overall': overall
        })
    
    logger.debug(f"Report cards for exam {exam.id}: {students.count()} students")
    
    return render(request, 'assessments/report_cards.html', {
        'exam': exam,
        'student_data': student_data,
        'school_name': SCHOOL_NAME,
        'school_address': SCHOOL_ADDRESS,
        'signatories': SIGNATORIES
    })

@login_required
@permission_required('assessments.view_overallperformance', raise_exception=True)
def batch_report_cards(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    user = request.user
    
    class_streams = Class.objects.filter(level=exam.class_level)
    registrations = StudentRegistration.objects.filter(
        current_class__in=class_streams,
        term=exam.term
    )
    students = Student.objects.filter(
        registrations__in=registrations,
        studentpass__term=exam.term,
        studentpass__is_valid=True
    ).distinct()
    
    results = Result.objects.filter(exam=exam, student__in=students)
    if user.groups.filter(name='Teacher').exists():
        results = results.filter(subject__teacher=user)
        students = students.filter(result__in=results).distinct()
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = []
    
    for student in students:
        student_results = results.filter(student=student)
        overall = OverallPerformance.objects.filter(student=student, exam=exam).first()
        
        elements.append(Paragraph(SCHOOL_NAME, styles['Title']))
        elements.append(Paragraph(SCHOOL_ADDRESS, ParagraphStyle(name='Address', parent=styles['Normal'], fontSize=10, alignment=1)))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph(
            f"Report Card for {student.application.first_name} {student.application.last_name}",
            styles['Heading2']
        ))
        elements.append(Spacer(1, 12))
        
        details_style = ParagraphStyle(name='Details', parent=styles['Normal'], fontSize=10)
        elements.append(Paragraph(
            f"Admission No: {student.application.admission_number}",
            details_style
        ))
        elements.append(Paragraph(
            f"Exam: {exam.name} - Term {exam.get_term_display()} - {exam.get_class_level_display()}",
            details_style
        ))
        elements.append(Spacer(1, 12))
        
        data = [['Subject', 'Marks', 'Grade', 'Comments']]
        for result in student_results:
            comments = result.comments if result.comments else 'N/A'
            data.append([
                result.subject.name,
                f"{result.marks_obtained}%",
                result.grade,
                comments[:50] + ('...' if len(comments) > 50 else '')
            ])
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 12))
        
        if overall:
            elements.append(Paragraph(
                f"Overall: Average Marks: {overall.average_marks:.2f}% - Result: {overall.result}",
                styles['Normal']
            ))
        elements.append(Spacer(1, 36))
        
        elements.append(Paragraph("Signatories", styles['Heading3']))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph(
            f"Principal: {SIGNATORIES['principal']} ___________________________",
            details_style
        ))
        elements.append(Paragraph(
            f"Class Teacher: {SIGNATORIES['class_teacher']} ___________________________",
            details_style
        ))
        elements.append(Paragraph(
            f"Date: May 14, 2025",
            details_style
        ))
        elements.append(Spacer(1, 36))
    
    doc.build(elements)
    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="batch_report_cards_exam_{exam.id}.pdf"'
    return response