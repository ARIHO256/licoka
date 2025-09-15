# setup_permissions.py
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType

def create_groups():
    groups = ['System Admin', 'Principal', 'Headteacher', 'DOS', 'Bursar', 'Class Teacher', 'Teacher', 'Warden']
    for group_name in groups:
        Group.objects.get_or_create(name=group_name)
    print("Groups created successfully.")

def assign_permissions(group_name, permissions):
    try:
        group = Group.objects.get(name=group_name)
        for app, model, perm in permissions:
            try:
                ct = ContentType.objects.get(app_label=app, model=model)
                permission = Permission.objects.get(codename=perm, content_type=ct)
                group.permissions.add(permission)
            except ContentType.DoesNotExist:
                print(f"ContentType for app_label={app}, model={model} does not exist.")
            except Permission.DoesNotExist:
                print(f"Permission with codename={perm} for {app}.{model} does not exist.")
        print(f"Permissions assigned to {group_name} successfully.")
    except Group.DoesNotExist:
        print(f"Group {group_name} does not exist.")

def setup_all_permissions():
    # System Admin: Full access
    assign_permissions('System Admin', [
        ('auth', 'user', 'add_user'),
        ('auth', 'user', 'change_user'),
        ('auth', 'user', 'delete_user'),
        ('auth', 'user', 'view_user'),
        ('admissions', 'studentapplication', 'view_studentapplication'),
        ('admissions', 'studentapplication', 'add_studentapplication'),
        ('admissions', 'studentapplication', 'change_studentapplication'),
        ('admissions', 'subject', 'view_subject'),
        ('admissions', 'subject', 'add_subject'),
        ('admissions', 'subject', 'change_subject'),
        ('registration', 'student', 'view_student'),
        ('registration', 'student', 'add_student'),
        ('registration', 'student', 'change_student'),
        ('registration', 'class', 'view_class'),
        ('registration', 'class', 'add_class'),
        ('registration', 'class', 'change_class'),
        ('assessments', 'exam', 'view_exam'),
        ('assessments', 'exam', 'add_exam'),
        ('assessments', 'exam', 'change_exam'),
        ('assessments', 'result', 'view_result'),
        ('assessments', 'result', 'add_result'),
        ('assessments', 'result', 'change_result'),
        ('assessments', 'overallperformance', 'view_overallperformance'),
        ('financials', 'studentaccount', 'view_studentaccount'),
        ('financials', 'studentaccount', 'add_studentaccount'),
        ('financials', 'studentaccount', 'change_studentaccount'),
        ('financials', 'feestructure', 'view_feestructure'),
        ('financials', 'feestructure', 'add_feestructure'),
        ('financials', 'clearancecard', 'view_clearancecard'),
        ('financials', 'clearancecard', 'add_clearancecard'),
        ('boarding', 'boardingapproval', 'view_boardingapproval'),
        ('boarding', 'boardingapproval', 'add_boardingapproval'),
        ('boarding', 'boardingapproval', 'change_boardingapproval'),
    ])

    # Principal: Oversight
    assign_permissions('Principal', [
        ('auth', 'user', 'add_user'),
        ('auth', 'user', 'change_user'),
        ('auth', 'user', 'delete_user'),
        ('auth', 'user', 'view_user'),
        ('admissions', 'studentapplication', 'view_studentapplication'),
        ('admissions', 'studentapplication', 'change_studentapplication'),
        ('admissions', 'subject', 'view_subject'),
        ('registration', 'student', 'view_student'),
        ('registration', 'student', 'change_student'),
        ('registration', 'class', 'view_class'),
        ('assessments', 'exam', 'view_exam'),
        ('assessments', 'result', 'view_result'),
        ('assessments', 'overallperformance', 'view_overallperformance'),
        ('financials', 'studentaccount', 'view_studentaccount'),
        ('financials', 'feestructure', 'view_feestructure'),
        ('financials', 'clearancecard', 'view_clearancecard'),
        ('boarding', 'boardingapproval', 'view_boardingapproval'),
        ('boarding', 'boardingapproval', 'change_boardingapproval'),
    ])

    # Headteacher: Admissions, registration, user management
    assign_permissions('Headteacher', [
        ('auth', 'user', 'add_user'),
        ('auth', 'user', 'change_user'),
        ('auth', 'user', 'delete_user'),
        ('auth', 'user', 'view_user'),
        ('admissions', 'studentapplication', 'view_studentapplication'),
        ('admissions', 'studentapplication', 'add_studentapplication'),
        ('admissions', 'studentapplication', 'change_studentapplication'),
        ('registration', 'student', 'view_student'),
        ('registration', 'student', 'add_student'),
        ('registration', 'student', 'change_student'),
        ('registration', 'class', 'view_class'),
        ('registration', 'class', 'change_class'),
        ('assessments', 'exam', 'view_exam'),
        ('assessments', 'result', 'view_result'),
        ('assessments', 'overallperformance', 'view_overallperformance'),
        ('boarding', 'boardingapproval', 'view_boardingapproval'),
        ('boarding', 'boardingapproval', 'change_boardingapproval'),
    ])

    # DOS: Exams, subjects
    assign_permissions('DOS', [
        ('admissions', 'studentapplication', 'view_studentapplication'),
        ('admissions', 'studentapplication', 'change_studentapplication'),
        ('admissions', 'subject', 'view_subject'),
        ('admissions', 'subject', 'add_subject'),
        ('admissions', 'subject', 'change_subject'),
        ('registration', 'student', 'view_student'),
        ('registration', 'student', 'add_student'),
        ('registration', 'student', 'change_student'),
        ('registration', 'class', 'view_class'),
        ('assessments', 'exam', 'view_exam'),
        ('assessments', 'exam', 'add_exam'),
        ('assessments', 'exam', 'change_exam'),
        ('assessments', 'result', 'view_result'),
        ('assessments', 'overallperformance', 'view_overallperformance'),
    ])

    # Bursar: Financials
    assign_permissions('Bursar', [
        ('financials', 'studentaccount', 'view_studentaccount'),
        ('financials', 'studentaccount', 'add_studentaccount'),
        ('financials', 'studentaccount', 'change_studentaccount'),
        ('financials', 'feestructure', 'view_feestructure'),
        ('financials', 'feestructure', 'add_feestructure'),
        ('financials', 'clearancecard', 'view_clearancecard'),
        ('financials', 'clearancecard', 'add_clearancecard'),
        ('registration', 'student', 'view_student'),
    ])

    # Class Teacher: Class performance
    assign_permissions('Class Teacher', [
        ('registration', 'student', 'view_student'),
        ('registration', 'class', 'view_class'),
        ('assessments', 'result', 'view_result'),
        ('assessments', 'overallperformance', 'view_overallperformance'),
    ])

    # Teacher: Mark entry
    assign_permissions('Teacher', [
        ('admissions', 'subject', 'view_subject'),
        ('registration', 'student', 'view_student'),
        ('assessments', 'result', 'view_result'),
        ('assessments', 'result', 'add_result'),
        ('assessments', 'result', 'change_result'),
    ])

    # Warden: Boarding approvals
    assign_permissions('Warden', [
        ('boarding', 'boardingapproval', 'view_boardingapproval'),
        ('boarding', 'boardingapproval', 'add_boardingapproval'),
        ('boarding', 'boardingapproval', 'change_boardingapproval'),
        ('registration', 'student', 'view_student'),
    ])

def main():
    create_groups()
    setup_all_permissions()
    print("Permission setup completed.")

if __name__ == "__main__":
    main()