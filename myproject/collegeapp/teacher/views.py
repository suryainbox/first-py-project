from django.shortcuts import render, redirect, get_object_or_404
# pyrefly: ignore [missing-import]
from .models import Teacher
from student.models import students, Attendance, Mark

# ── Course slug mapping ──────────────────────────────────────────────────────
COURSES = {
    'bsc-cs': {
        'name': 'B.Sc. Computer Science',
        'icon': '💻',
        'colour': 'indigo',
        'subjects': ['Mathematics', 'Physics', 'Computer Science', 'English'],
    },
    'bcom': {
        'name': 'B.Com',
        'icon': '📈',
        'colour': 'teal',
        'subjects': ['Accountancy', 'Business Studies', 'Economics', 'English'],
    },
    'bba': {
        'name': 'BBA',
        'icon': '🏢',
        'colour': 'rose',
        'subjects': ['Management', 'Marketing', 'Finance', 'English'],
    },
    'bca': {
        'name': 'BCA',
        'icon': '🖥️',
        'colour': 'violet',
        'subjects': ['Programming', 'Database Systems', 'Networking', 'Mathematics'],
    },
    'ba-english': {
        'name': 'BA English',
        'icon': '📖',
        'colour': 'amber',
        'subjects': ['Literature', 'Linguistics', 'Creative Writing', 'Communication Skills'],
    },
    'bttm': {
        'name': 'BTTM',
        'icon': '✈️',
        'colour': 'sky',
        'subjects': ['Tourism Management', 'Travel Operations', 'Hospitality', 'Geography'],
    },
    'etc': {
        'name': 'ETC',
        'icon': '⚡',
        'colour': 'orange',
        'subjects': ['Electronics', 'Communication Systems', 'Circuit Design', 'Mathematics'],
    },
}

def _get_teacher_or_redirect(request):
    """Return (Teacher instance, None) or (None, redirect response)."""
    teacher_id = request.session.get('teacher_id')
    if not teacher_id:
        return None, redirect('teacher_login')
    try:
        return Teacher.objects.get(id=teacher_id), None
    except Teacher.DoesNotExist:
        return None, redirect('teacher_login')


# ── Auth views ───────────────────────────────────────────────────────────────

def teacher_index(request):
    return render(request, 'teacher/teacher_index.html')


def teacher_register(request):
    if request.method == "POST":
        name     = request.POST.get('name')
        username = request.POST.get('username')
        password = request.POST.get('password')
        if Teacher.objects.filter(username=username).exists():
            return render(request, 'teacher/teacher_register.html', {'error': 'Username already exists'})
        Teacher(name=name, username=username, password=password).save()
        return redirect('teacher_login')
    return render(request, 'teacher/teacher_register.html')


def teacher_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        try:
            teacher = Teacher.objects.get(username=username, password=password)
            request.session['teacher_id'] = teacher.id
            return redirect('teacher_home')
        except Teacher.DoesNotExist:
            return render(request, 'teacher/teacher_login.html', {'error': 'Invalid Username or Password'})
    request.session.pop('teacher_id', None)
    return render(request, 'teacher/teacher_login.html')


# ── Home: course cards + search + add student ────────────────────────────────

def teacher_home(request):
    teacher, redir = _get_teacher_or_redirect(request)
    if redir:
        return redir

    add_success = None
    add_error   = None

    # ── POST: Add a new student ──────────────────────────────────────────────
    if request.method == 'POST':
        name     = request.POST.get('name', '').strip()
        regno    = request.POST.get('regno', '').strip()
        email    = request.POST.get('email', '').strip()
        phone    = request.POST.get('phone', '').strip()
        course   = request.POST.get('course', '').strip()
        password = request.POST.get('password', '').strip()

        if not all([name, regno, email, phone, course, password]):
            add_error = 'All fields are required.'
        elif students.objects.filter(regno=regno).exists():
            add_error = f'Register number "{regno}" already exists.'
        else:
            try:
                students(
                    name=name, regno=regno, email=email,
                    phone=int(phone), course=course, password=password
                ).save()
                add_success = f'Student "{name}" added to {course} successfully!'
            except Exception as e:
                add_error = f'Error saving student: {e}'

    # ── GET search ───────────────────────────────────────────────────────────
    query          = request.GET.get('q', '').strip()
    search_results = None
    if query:
        search_results = (students.objects.filter(name__icontains=query) |
                          students.objects.filter(regno__icontains=query)).distinct()

    # ── Course cards ─────────────────────────────────────────────────────────
    course_cards = []
    for slug, info in COURSES.items():
        count = students.objects.filter(course__icontains=info['name']).count()
        course_cards.append({
            'slug':   slug,
            'name':   info['name'],
            'icon':   info['icon'],
            'colour': info['colour'],
            'count':  count,
        })

    return render(request, 'teacher/teacher_home.html', {
        'teacher':        teacher,
        'course_cards':   course_cards,
        'total_students': students.objects.count(),
        'query':          query,
        'search_results': search_results,
        'add_success':    add_success,
        'add_error':      add_error,
        'course_choices': [info['name'] for info in COURSES.values()],
    })


# ── Course: list students ────────────────────────────────────────────────────

def teacher_course(request, course_slug):
    teacher, redir = _get_teacher_or_redirect(request)
    if redir:
        return redir

    course_info = COURSES.get(course_slug)
    if not course_info:
        return redirect('teacher_home')

    # Filter students by course name (case-insensitive)
    course_students = students.objects.filter(course__icontains=course_info['name'])

    return render(request, 'teacher/teacher_course.html', {
        'teacher':         teacher,
        'course_info':     course_info,
        'course_slug':     course_slug,
        'course_students': course_students,
    })


# ── Student detail: manage one student ──────────────────────────────────────

def teacher_student_detail(request, student_id):
    teacher, redir = _get_teacher_or_redirect(request)
    if redir:
        return redir

    student = get_object_or_404(students, id=student_id)
    attendance_records = Attendance.objects.filter(student=student)
    mark_records       = Mark.objects.filter(student=student).order_by('semester', 'subject')
    success = request.GET.get('success')

    return render(request, 'teacher/teacher_student_detail.html', {
        'teacher':            teacher,
        'student':            student,
        'attendance_records': attendance_records,
        'mark_records':       mark_records,
        'success':            success,
        'semesters':          [f'Semester {i}' for i in range(1, 7)],
        'subjects':           ['Mathematics', 'Physics', 'Computer Science', 'English'],
    })


# ── POST: update attendance for a student ───────────────────────────────────

def teacher_update_attendance(request, student_id):
    teacher, redir = _get_teacher_or_redirect(request)
    if redir:
        return redir

    if request.method == "POST":
        student = get_object_or_404(students, id=student_id)
        subject = request.POST.get('subject')
        total   = int(request.POST.get('total', 0))
        present = int(request.POST.get('present', 0))

        rec, created = Attendance.objects.get_or_create(
            student=student, subject=subject,
            defaults={'total_classes': total, 'present_classes': present}
        )
        if not created:
            rec.total_classes   = total
            rec.present_classes = present
            rec.save()

    return redirect(f'/teacher/student/{student_id}/?success=attendance')


# ── POST: update marks for a student ────────────────────────────────────────

def teacher_update_marks(request, student_id):
    teacher, redir = _get_teacher_or_redirect(request)
    if redir:
        return redir

    if request.method == "POST":
        student  = get_object_or_404(students, id=student_id)
        semester = request.POST.get('semester')
        subject  = request.POST.get('subject')
        internal = int(request.POST.get('internal', 0))
        external = int(request.POST.get('external', 0))

        rec, created = Mark.objects.get_or_create(
            student=student, semester=semester, subject=subject,
            defaults={'internal_marks': internal, 'external_marks': external}
        )
        if not created:
            rec.internal_marks = internal
            rec.external_marks = external
            rec.save()

    return redirect(f'/teacher/student/{student_id}/?success=marks')


# ── POST: update status for a student ───────────────────────────────────────

def teacher_update_status(request, student_id):
    teacher, redir = _get_teacher_or_redirect(request)
    if redir:
        return redir

    if request.method == "POST":
        student   = get_object_or_404(students, id=student_id)
        behaviour = request.POST.get('behaviour')
        academic  = request.POST.get('academic')
        student.behaviour_status = behaviour
        student.academic_status  = academic
        student.save()

    return redirect(f'/teacher/student/{student_id}/?success=status')
