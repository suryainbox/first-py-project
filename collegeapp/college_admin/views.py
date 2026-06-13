from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponseBadRequest
from student.models import students, Fee, Attendance, Mark
from teacher.models import Teacher
# pyrefly: ignore [missing-import]
from .models import CollegeClass, Subject, TeacherAssignment
from django.db.models import Avg

# ── Auth Helper ──────────────────────────────────────────────────────────────

def _admin_required(request):
    return request.session.get('admin_logged_in', False)

# ── Auth Views ───────────────────────────────────────────────────────────────

def admin_login(request):
    if request.method == 'POST':
        user = request.POST.get('username')
        passw = request.POST.get('password')
        if user == 'admin' and passw == 'admin123':
            request.session['admin_logged_in'] = True
            return redirect('admin_dashboard')
        else:
            return render(request, 'college_admin/admin_login.html', {'error': 'Invalid credentials'})
    return render(request, 'college_admin/admin_login.html')

def admin_logout(request):
    request.session.pop('admin_logged_in', None)
    return redirect('admin_login')

# ── Dashboard ────────────────────────────────────────────────────────────────

def admin_dashboard(request):
    if not _admin_required(request):
        return redirect('admin_login')
        
    context = {
        'student_count': students.objects.count(),
        'teacher_count': Teacher.objects.count(),
        'class_count': CollegeClass.objects.count(),
        'subject_count': Subject.objects.count(),
        'recent_students': students.objects.all().order_by('-id')[:5],
        'recent_teachers': Teacher.objects.all().order_by('-id')[:5],
    }
    return render(request, 'college_admin/admin_dashboard.html', context)

# ── Students ─────────────────────────────────────────────────────────────────

def admin_students(request):
    if not _admin_required(request): return redirect('admin_login')
    
    query = request.GET.get('q', '')
    if query:
        student_list = students.objects.filter(name__icontains=query) | students.objects.filter(regno__icontains=query)
    else:
        student_list = students.objects.all()
        
    classes = CollegeClass.objects.all()
    return render(request, 'college_admin/admin_students.html', {
        'students': student_list,
        'query': query,
        'classes': classes
    })

def admin_add_student(request):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        name = request.POST.get('name')
        regno = request.POST.get('regno')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        course = request.POST.get('course')
        password = request.POST.get('password')
        
        if students.objects.filter(regno=regno).exists():
            messages.error(request, 'Register number already exists')
        else:
            students(name=name, regno=regno, email=email, phone=phone, course=course, password=password).save()
            messages.success(request, 'Student added successfully')
    return redirect('admin_students')

def admin_delete_student(request, student_id):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        get_object_or_404(students, id=student_id).delete()
        messages.success(request, 'Student deleted successfully')
    return redirect('admin_students')

# ── Teachers ─────────────────────────────────────────────────────────────────

def admin_teachers(request):
    if not _admin_required(request): return redirect('admin_login')
    
    query = request.GET.get('q', '')
    if query:
        teacher_list = Teacher.objects.filter(name__icontains=query) | Teacher.objects.filter(username__icontains=query)
    else:
        teacher_list = Teacher.objects.all()
        
    return render(request, 'college_admin/admin_teachers.html', {
        'teachers': teacher_list,
        'query': query
    })

def admin_add_teacher(request):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if Teacher.objects.filter(username=username).exists():
            messages.error(request, 'Teacher username already exists')
        else:
            Teacher(name=name, username=username, password=password).save()
            messages.success(request, 'Teacher added successfully')
    return redirect('admin_teachers')

def admin_delete_teacher(request, teacher_id):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        get_object_or_404(Teacher, id=teacher_id).delete()
        messages.success(request, 'Teacher deleted successfully')
    return redirect('admin_teachers')

# ── Classes and Subjects ─────────────────────────────────────────────────────

def admin_classes(request):
    if not _admin_required(request): return redirect('admin_login')
    classes = CollegeClass.objects.prefetch_related('subjects').all()
    return render(request, 'college_admin/admin_classes.html', {'classes': classes})

def admin_add_class(request):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        if CollegeClass.objects.filter(code=code).exists():
            messages.error(request, 'Class code already exists')
        else:
            CollegeClass.objects.create(name=name, code=code)
            messages.success(request, 'Class added successfully')
    return redirect('admin_classes')

def admin_delete_class(request, class_id):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        get_object_or_404(CollegeClass, id=class_id).delete()
        messages.success(request, 'Class deleted successfully')
    return redirect('admin_classes')

def admin_add_subject(request):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        name = request.POST.get('name')
        class_id = request.POST.get('class_id')
        college_class = get_object_or_404(CollegeClass, id=class_id)
        Subject.objects.create(name=name, college_class=college_class)
        messages.success(request, 'Subject added successfully')
    return redirect('admin_classes')

def admin_delete_subject(request, subject_id):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        get_object_or_404(Subject, id=subject_id).delete()
        messages.success(request, 'Subject deleted successfully')
    return redirect('admin_classes')

# ── Teacher Assignments ──────────────────────────────────────────────────────

def admin_assignments(request):
    if not _admin_required(request): return redirect('admin_login')
    assignments = TeacherAssignment.objects.select_related('teacher', 'subject__college_class').all()
    teachers = Teacher.objects.all()
    subjects = Subject.objects.select_related('college_class').all()
    
    return render(request, 'college_admin/admin_assignments.html', {
        'assignments': assignments,
        'teachers': teachers,
        'subjects': subjects
    })

def admin_add_assignment(request):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        teacher_id = request.POST.get('teacher_id')
        subject_id = request.POST.get('subject_id')
        
        teacher = get_object_or_404(Teacher, id=teacher_id)
        subject = get_object_or_404(Subject, id=subject_id)
        
        if TeacherAssignment.objects.filter(teacher=teacher, subject=subject).exists():
            messages.error(request, 'Assignment already exists')
        else:
            TeacherAssignment.objects.create(teacher=teacher, subject=subject)
            messages.success(request, 'Teacher assigned successfully')
    return redirect('admin_assignments')

def admin_delete_assignment(request, assignment_id):
    if not _admin_required(request): return redirect('admin_login')
    if request.method == 'POST':
        get_object_or_404(TeacherAssignment, id=assignment_id).delete()
        messages.success(request, 'Assignment removed successfully')
    return redirect('admin_assignments')

# ── Fee Management ────────────────────────────────────────────────────────

def admin_fees(request):
    if not _admin_required(request):
        return redirect('admin_login')
    status_filter = request.GET.get('status', 'All')
    if status_filter and status_filter != 'All':
        fees = Fee.objects.filter(status=status_filter).select_related('student')
    else:
        fees = Fee.objects.all().select_related('student')
    students_list = students.objects.all()
    fee_structure = [
        {'course': 'BCA', 'amount': 21500, 'type': 'Semester'},
        {'course': 'B.Com', 'amount': 17000, 'type': 'Semester'},
        {'course': 'BTTM', 'amount': 13000, 'type': 'Semester'},
        {'course': 'B.Sc. Computer Science', 'amount': 20000, 'type': 'Semester'},
        {'course': 'BBA', 'amount': 18500, 'type': 'Semester'},
        {'course': 'BA English', 'amount': 12000, 'type': 'Semester'},
        {'course': 'ETC', 'amount': 22000, 'type': 'Semester'},
    ]
    return render(request, 'college_admin/admin_fees.html', {
        'fees': fees,
        'status_filter': status_filter,
        'students': students_list,
        'fee_structure': fee_structure
    })

def admin_add_fee(request):
    if not _admin_required(request):
        return redirect('admin_login')
    if request.method != 'POST':
        return HttpResponseBadRequest('Invalid request method')
    try:
        student_id = request.POST.get('student_id')
        fee_type = request.POST.get('fee_type')
        amount = request.POST.get('amount')
        due_date = request.POST.get('due_date')
        status = request.POST.get('status', 'Pending')
        if not all([student_id, fee_type, amount, due_date]):
            raise ValueError('All fields are required')
        student = get_object_or_404(students, id=student_id)
        # Cast amount to Decimal, validate
        from decimal import Decimal, InvalidOperation
        amount_decimal = Decimal(amount)
        Fee.objects.create(
            student=student,
            fee_type=fee_type,
            amount=amount_decimal,
            due_date=due_date,
            status=status,
        )
        messages.success(request, 'Fee record added successfully')
    except (ValueError, InvalidOperation) as e:
        messages.error(request, f'Error adding fee: {e}')
    except Exception as e:
        messages.error(request, f'Unexpected error: {e}')
    return redirect('admin_fees')

def admin_delete_fee(request, fee_id):
    if not _admin_required(request):
        return redirect('admin_login')
    if request.method != 'POST':
        return HttpResponseBadRequest('Invalid request method')
    try:
        fee = get_object_or_404(Fee, id=fee_id)
        fee.delete()
        messages.success(request, 'Fee record deleted successfully')
    except Exception as e:
        messages.error(request, f'Error deleting fee: {e}')
    return redirect('admin_fees')

def admin_mark_fee_paid(request, fee_id):
    if not _admin_required(request):
        return redirect('admin_login')
    if request.method != 'POST':
        return HttpResponseBadRequest('Invalid request method')
    try:
        fee = get_object_or_404(Fee, id=fee_id)
        fee.status = 'Paid'
        fee.save()
        messages.success(request, 'Fee marked as paid')
    except Exception as e:
        messages.error(request, f'Error marking fee as paid: {e}')
    return redirect('admin_fees')
def admin_reports(request):
    if not _admin_required(request):
        return redirect('admin_login')
    # Aggregate basic statistics for the dashboard
    total_students = students.objects.count()
    total_teachers = Teacher.objects.count()
    total_fees = Fee.objects.count()
    total_fees_paid = Fee.objects.filter(status='Paid').count()
    total_fees_due = total_fees - total_fees_paid
    context = {
        'total_students': total_students,
        'total_teachers': total_teachers,
        'total_fees': total_fees,
        'total_fees_paid': total_fees_paid,
        'total_fees_due': total_fees_due,
    }
    return render(request, 'college_admin/admin_reports.html', context)


def admin_student_report(request, student_id):
    if not _admin_required(request):
        return redirect('admin_login')
    student = get_object_or_404(students, id=student_id)
    fees = Fee.objects.filter(student=student)
    # Placeholder for additional data like attendance and marks
    context = {
        'student': student,
        'fees': fees,
    }
    return render(request, 'college_admin/admin_student_report.html', context)

def admin_student_fees(request):
    """List all students with a summary of their fee records."""
    if not _admin_required(request):
        return redirect('admin_login')
    # Annotate each student with total fees, paid, due counts
    from django.db.models import Count, Sum, Q
    students_qs = students.objects.annotate(
        fee_total=Sum('fees__amount'),
        fee_paid=Count('fees', filter=Q(fees__status='Paid')),
        fee_pending=Count('fees', filter=Q(fees__status='Pending')),
    )
    return render(request, 'college_admin/admin_student_fees.html', {'students': students_qs})

# ── Courses Management ────────────────────────────────────────────────────

def admin_courses(request):
    if not _admin_required(request):
        return redirect('admin_login')
    classes = CollegeClass.objects.all()
    return render(request, 'college_admin/admin_courses.html', {'classes': classes})

def admin_add_course(request):
    if not _admin_required(request):
        return redirect('admin_login')
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        if CollegeClass.objects.filter(code=code).exists():
            messages.error(request, 'Class code already exists')
        else:
            CollegeClass.objects.create(name=name, code=code)
            messages.success(request, 'Class added successfully')
    return redirect('admin_courses')

def admin_edit_course(request, class_id):
    if not _admin_required(request):
        return redirect('admin_login')
    college_class = get_object_or_404(CollegeClass, id=class_id)
    if request.method == 'POST':
        college_class.name = request.POST.get('name')
        college_class.code = request.POST.get('code')
        college_class.save()
        messages.success(request, 'Class updated successfully')
        return redirect('admin_courses')
    return render(request, 'college_admin/admin_edit_course.html', {'class': college_class})

def admin_delete_course(request, class_id):
    if not _admin_required(request):
        return redirect('admin_login')
    if request.method == 'POST':
        get_object_or_404(CollegeClass, id=class_id).delete()
        messages.success(request, 'Class deleted successfully')
    return redirect('admin_courses')

# ── Subjects Management ───────────────────────────────────────────────────

def admin_subjects(request):
    if not _admin_required(request):
        return redirect('admin_login')
    subjects = Subject.objects.select_related('college_class').all()
    classes = CollegeClass.objects.all()
    return render(request, 'college_admin/admin_subjects.html', {'subjects': subjects, 'classes': classes})

def admin_edit_subject(request, subject_id):
    if not _admin_required(request):
        return redirect('admin_login')
    subject = get_object_or_404(Subject, id=subject_id)
    if request.method == 'POST':
        subject.name = request.POST.get('name')
        class_id = request.POST.get('class_id')
        subject.college_class = get_object_or_404(CollegeClass, id=class_id)
        subject.save()
        messages.success(request, 'Subject updated successfully')
        return redirect('admin_subjects')
    classes = CollegeClass.objects.all()
    return render(request, 'college_admin/admin_edit_subject.html', {'subject': subject, 'classes': classes})

def admin_delete_subject(request, subject_id):
    if not _admin_required(request):
        return redirect('admin_login')
    if request.method == 'POST':
        get_object_or_404(Subject, id=subject_id).delete()
        messages.success(request, 'Subject deleted successfully')
    return redirect('admin_subjects')
