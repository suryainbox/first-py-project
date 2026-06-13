from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
# pyrefly: ignore [missing-import]
from .models import students, Attendance, Mark, Notification, Fee

def index(request):
    return render(request,'index.html')


def register(request):
    if request.method=="POST":
     name = request.POST.get('name')
     regno = request.POST.get('regno')
     password = request.POST.get('password')
     email = request.POST.get('email')
     phone = request.POST.get('phone')

     student=students(
         regno=regno,
         password=password,
         name=name,
         email=email,
         phone=phone
         
     )
     student.save()
     return redirect('login')
        
    
    return render(request,'register.html')

def login(request):
  if request.method=='POST':
         regno=request.POST.get('regno')
         password=request.POST.get('password')
         try:
          student=students.objects.get(regno=regno,password=password)
          request.session['student_id'] = student.id
          return redirect('home')
         except students.DoesNotExist:
            return render(request,'login.html',{'error':'invalid Register Number or Password'})

  request.session.pop('student_id', None)
  return render(request,'login.html')




def home(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('login')
    try:
        student = students.objects.get(id=student_id)
    except students.DoesNotExist:
        return redirect('login')
    return render(request, 'home.html', {'student': student})

def status(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('login')
    try:
        student = students.objects.get(id=student_id)
    except students.DoesNotExist:
        return redirect('login')
    return render(request, 'status.html', {'student': student})

def profile(request):
  student_id = request.session.get('student_id')
  student = None
  if student_id:
      try:
          student = students.objects.get(id=student_id)
      except students.DoesNotExist:
          pass

  if request.method == "POST":
      if student:
          # Update the student fields that exist in the database model
          phone_str = request.POST.get('phone')
          if phone_str and phone_str.strip().isdigit():
              student.phone = int(phone_str)
          email_str = request.POST.get('email')
          if email_str:
              student.email = email_str
          regno_str = request.POST.get('regno')
          if regno_str:
              student.regno = regno_str
          course_str = request.POST.get('course')
          if course_str:
              student.course = course_str
          student.save()
          return redirect('home')
      else:
          return redirect('login')

  return render(request,'profile.html',{'student':student})

def attendance(request):
  student_id = request.session.get('student_id')
  if not student_id:
      return redirect('login')
  
  try:
      student = students.objects.get(id=student_id)
  except students.DoesNotExist:
      return redirect('login')

  # Fetch or seed dummy attendance records for the student if none exist
  records = Attendance.objects.filter(student=student)
  if not records.exists():
      Attendance.objects.create(student=student, subject="Mathematics", total_classes=40, present_classes=36)
      Attendance.objects.create(student=student, subject="Physics", total_classes=35, present_classes=28)
      Attendance.objects.create(student=student, subject="Computer Science", total_classes=45, present_classes=42)
      Attendance.objects.create(student=student, subject="English", total_classes=30, present_classes=27)
      records = Attendance.objects.filter(student=student)

  records_list = list(records)
  for r in records_list:
      r.status_class = 'status-safe' if r.percentage >= 75 else 'status-low'
      r.bg_class = 'bg-safe' if r.percentage >= 75 else 'bg-low'

  total_all = sum(r.total_classes for r in records_list)
  present_all = sum(r.present_classes for r in records_list)
  overall_percentage = round((present_all / total_all * 100), 2) if total_all > 0 else 0.0
  overall_status_class = 'status-safe' if overall_percentage >= 75 else 'status-low'

  return render(request, 'attendance.html', {
      'student': student,
      'records': records_list,
      'overall_percentage': overall_percentage,
      'overall_status_class': overall_status_class,
      'total_all': total_all,
      'present_all': present_all,
  })

def marks(request):
  student_id = request.session.get('student_id')
  if not student_id:
      return redirect('login')
  
  try:
      student = students.objects.get(id=student_id)
  except students.DoesNotExist:
      return redirect('login')

  # Fetch or seed dummy marks records for the student if none exist
  records = Mark.objects.filter(student=student)
  if not records.exists():
      # Semester 1
      Mark.objects.create(student=student, semester="Semester 1", subject="Mathematics", internal_marks=18, external_marks=70)
      Mark.objects.create(student=student, semester="Semester 1", subject="Physics", internal_marks=16, external_marks=62)
      Mark.objects.create(student=student, semester="Semester 1", subject="Computer Science", internal_marks=19, external_marks=75)
      Mark.objects.create(student=student, semester="Semester 1", subject="English", internal_marks=17, external_marks=66)

      # Semester 2
      Mark.objects.create(student=student, semester="Semester 2", subject="Mathematics", internal_marks=17, external_marks=72)
      Mark.objects.create(student=student, semester="Semester 2", subject="Physics", internal_marks=15, external_marks=64)
      Mark.objects.create(student=student, semester="Semester 2", subject="Computer Science", internal_marks=18, external_marks=76)
      Mark.objects.create(student=student, semester="Semester 2", subject="English", internal_marks=16, external_marks=68)

      # Semester 3
      Mark.objects.create(student=student, semester="Semester 3", subject="Mathematics", internal_marks=19, external_marks=74)
      Mark.objects.create(student=student, semester="Semester 3", subject="Physics", internal_marks=17, external_marks=66)
      Mark.objects.create(student=student, semester="Semester 3", subject="Computer Science", internal_marks=20, external_marks=78)
      Mark.objects.create(student=student, semester="Semester 3", subject="English", internal_marks=18, external_marks=70)
      
      records = Mark.objects.filter(student=student)

  semesters_data = []
  for i in range(1, 7):
      sem_name = f"Semester {i}"
      sem_marks = records.filter(semester=sem_name)
      if sem_marks.exists():
          total_internal = sum(m.internal_marks for m in sem_marks)
          total_external = sum(m.external_marks for m in sem_marks)
          total_all = sum(m.total_marks for m in sem_marks)
          percentage = round((total_all / 400 * 100), 2)
          has_marks = True
      else:
          total_internal = 0
          total_external = 0
          total_all = 0
          percentage = 0.0
          has_marks = False
      
      semesters_data.append({
          'num': i,
          'name': sem_name,
          'marks': sem_marks,
          'total_internal': total_internal,
          'total_external': total_external,
          'total_all': total_all,
          'percentage': percentage,
          'has_marks': has_marks
      })

  return render(request, 'marks.html', {
      'student': student,
      'semesters_data': semesters_data,
  })

COURSES_CURRICULUM = {
    'B.Sc. Computer Science': {
        'Semester 1': ['Mathematics I', 'Physics I', 'English I', 'Introduction to Programming'],
        'Semester 2': ['Discrete Mathematics', 'Applied Physics', 'Technical Communication', 'Data Structures & Algorithms'],
        'Semester 3': ['Operating Systems', 'Digital Electronics', 'Database Management Systems', 'Object Oriented Programming (C++)'],
        'Semester 4': ['Computer Networks', 'Computer Architecture', 'Software Engineering', 'Java Programming'],
        'Semester 5': ['Web Technologies', 'Theory of Computation', 'Artificial Intelligence', 'Information & Cyber Security'],
        'Semester 6': ['Machine Learning', 'Cloud Computing', 'Mobile App Development', 'Major Project & Viva Voce']
    },
    'B.Com': {
        'Semester 1': ['Financial Accounting I', 'Business Organization', 'English I', 'Micro Economics'],
        'Semester 2': ['Financial Accounting II', 'Business Management', 'Business Communication', 'Macro Economics'],
        'Semester 3': ['Corporate Accounting I', 'Business Law', 'Marketing Management', 'Business Statistics'],
        'Semester 4': ['Corporate Accounting II', 'Company Law', 'Financial Management', 'Cost Accounting'],
        'Semester 5': ['Income Tax Law & Practice I', 'Auditing', 'Indirect Taxes', 'Banking & Insurance'],
        'Semester 6': ['Income Tax Law & Practice II', 'Management Accounting', 'International Business', 'Project & Viva']
    },
    'BBA': {
        'Semester 1': ['Principles of Management', 'Business Economics', 'English I', 'Computer Applications'],
        'Semester 2': ['Organizational Behaviour', 'Business Mathematics', 'Business Communication', 'Financial Accounting'],
        'Semester 3': ['Human Resource Management', 'Marketing Management', 'Management Accounting', 'Business Law'],
        'Semester 4': ['Financial Management', 'Production & Operations Management', 'Research Methodology', 'Business Environment'],
        'Semester 5': ['Strategic Management', 'Consumer Behaviour', 'Industrial Relations', 'Management Information Systems'],
        'Semester 6': ['Entrepreneurship Development', 'International Business', 'Services Marketing', 'Comprehensive Project']
    },
    'BCA': {
        'Semester 1': ['Programming Fundamentals (C)', 'Mathematics I', 'English I', 'Computer Fundamentals'],
        'Semester 2': ['Data Structures', 'Database Management Systems', 'Discrete Mathematics', 'Technical Communication'],
        'Semester 3': ['Object Oriented Programming (C++)', 'Operating Systems', 'Software Engineering', 'Numerical Methods'],
        'Semester 4': ['Java Programming', 'Computer Networks', 'Web Technologies', 'System Software'],
        'Semester 5': ['Python Programming', 'Software Testing', 'Computer Architecture', 'Cloud Computing'],
        'Semester 6': ['Mobile App Development', 'Information Security', 'Internet of Things', 'Project & Viva']
    },
    'BA English': {
        'Semester 1': ['English Literature I', 'History of English Language', 'Grammar & Usage', 'Intro to Communication'],
        'Semester 2': ['English Literature II', 'Poetry & Prose', 'Phonetics & Linguistics', 'Technical Writing'],
        'Semester 3': ['Shakespearean Drama', 'American Literature', 'Indian Writing in English', 'Journalism'],
        'Semester 4': ['Victorian Novel', 'Romantic Poetry', 'Creative Writing', 'Mass Media'],
        'Semester 5': ['Modern Literature', 'Literary Criticism', 'Postcolonial Studies', "Women's Writings"],
        'Semester 6': ['Contemporary Drama', 'Comparative Literature', 'World Literature', 'Research Project']
    },
    'BTTM': {
        'Semester 1': ['Principles of Tourism', 'Tourism Geography', 'English I', 'Fundamentals of Management'],
        'Semester 2': ['Tourism Products of India', 'Travel Agency & Tour Operations', 'Tourism Economics', 'Business Communication'],
        'Semester 3': ['International Tourism', 'Tourism Marketing', 'Hotel Operations', 'Human Resource Management'],
        'Semester 4': ['Eco-tourism', 'Ticketing & Air Cargo', 'Event Management', 'French Language'],
        'Semester 5': ['Sustainable Tourism', 'Tourism Policy & Planning', 'Entrepreneurship in Tourism', 'IT in Tourism'],
        'Semester 6': ['Global Distribution Systems (GDS)', 'Destination Management', 'Tourism Law', 'Project Report & Internship']
    },
    'ETC': {
        'Semester 1': ['Engineering Mathematics I', 'Basic Electronics', 'Physics', 'English I'],
        'Semester 2': ['Engineering Mathematics II', 'Circuit Theory', 'Digital Electronics', 'Programming in C'],
        'Semester 3': ['Analog Circuits', 'Signals & Systems', 'Electromagnetic Fields', 'Electronic Measurements'],
        'Semester 4': ['Microprocessors & Microcontrollers', 'Analog Communication', 'Control Systems', 'Object Oriented Programming'],
        'Semester 5': ['Digital Communication', 'Antennas & Wave Propagation', 'VLSI Design', 'Digital Signal Processing'],
        'Semester 6': ['Wireless Communication', 'Optical Fiber Communication', 'Embedded Systems', 'Project & Seminar']
    }
}

def get_curriculum(course_name):
    norm_name = (course_name or "").strip().lower()
    if "b.com" in norm_name or "commerce" in norm_name:
        key = 'B.Com'
    elif "bba" in norm_name or "business" in norm_name:
        key = 'BBA'
    elif "bca" in norm_name:
        key = 'BCA'
    elif "english" in norm_name:
        key = 'BA English'
    elif "bttm" in norm_name:
        key = 'BTTM'
    elif "etc" in norm_name:
        key = 'ETC'
    else:
        key = 'B.Sc. Computer Science'
    return key, COURSES_CURRICULUM[key]

def courses(request):
  student_id = request.session.get('student_id')
  if not student_id:
      return redirect('login')
  
  try:
      student = students.objects.get(id=student_id)
  except students.DoesNotExist:
      return redirect('login')

  course_name = student.course or 'B.Sc. Computer Science'
  resolved_title, curriculum = get_curriculum(course_name)

  semesters_list = []
  for sem_name, subjects in curriculum.items():
      semesters_list.append({
          'name': sem_name,
          'subjects': subjects
      })

  return render(request, 'courses.html', {
      'student': student,
      'course_name': course_name,
      'semesters': semesters_list
  })

def notifications(request):
  student_id = request.session.get('student_id')
  if not student_id:
      return redirect('login')
  
  try:
      student = students.objects.get(id=student_id)
  except students.DoesNotExist:
      return redirect('login')

  # Fetch or seed dummy notifications if none exist
  notes = Notification.objects.all().order_by('-created_at')
  if not notes.exists():
      Notification.objects.create(
          category="Exam Dates",
          title="Semester 2 Final Examinations Schedule",
          message="The final examinations for Semester 2 will commence on June 15, 2026. The detailed subject-wise timetable is available on the notice board and college portal. Please make sure to collect your hall tickets by June 10."
      )
      Notification.objects.create(
          category="Result Publications",
          title="Semester 1 Revaluation Results Published",
          message="Revaluation results for the Semester 1 regular examinations held in December 2025 have been officially published. Students can view their updated grade cards by visiting the office or downloading from the portal."
      )
      Notification.objects.create(
          category="College Programmes",
          title="Annual Cultural Fest - 'Tarang 2026'",
          message="We are excited to announce that the annual college cultural festival 'Tarang 2026' will be held on June 10 and 11, 2026. Events include group dance, music bands, arts exhibitions, and drama. Registration for individual/group items is open until June 5."
      )
      Notification.objects.create(
          category="Exam Dates",
          title="Practical Examination Dates - Computer Science",
          message="The laboratory/practical exams for Computer Science (Data Structures Lab) will be conducted on June 8 and June 9, 2026. Attendance is mandatory. Bring your certified lab record books."
      )
      Notification.objects.create(
          category="College Programmes",
          title="Campus Placement Drive - TechSolutions Inc.",
          message="TechSolutions Inc. is conducting a pool campus recruitment drive at our auditorium on June 4, 2026, starting at 9:30 AM. Eligible students from B.Sc. Computer Science and BBA can register at the placement cell."
      )
      notes = Notification.objects.all().order_by('-created_at')

  return render(request, 'notifications.html', {
      'student': student,
      'notifications': notes
  })

def fees(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('login')
    try:
        student = students.objects.get(id=student_id)
    except students.DoesNotExist:
        return redirect('login')

    # Fetch or seed dummy fee records for the student if none exist
    my_fees = Fee.objects.filter(student=student).order_by('due_date')
    if not my_fees.exists():
        from datetime import date, timedelta
        # Determine base amount based on student course
        course_name = (student.course or "").strip().lower()
        if "bca" in course_name:
            base_amount = 21500
        elif "b.com" in course_name or "bcom" in course_name:
            base_amount = 17000
        elif "bttm" in course_name:
            base_amount = 13000
        elif "bba" in course_name:
            base_amount = 18500
        elif "english" in course_name:
            base_amount = 12000
        else:
            base_amount = 20000

        # Seed some fee records
        Fee.objects.create(
            student=student,
            fee_type="Semester 1 Tuition Fee",
            amount=base_amount,
            due_date=date.today() - timedelta(days=90),
            status="Paid"
        )
        Fee.objects.create(
            student=student,
            fee_type="Semester 2 Tuition Fee",
            amount=base_amount,
            due_date=date.today() + timedelta(days=30),
            status="Pending"
        )
        Fee.objects.create(
            student=student,
            fee_type="Library & Laboratory Fee",
            amount=1500,
            due_date=date.today() + timedelta(days=15),
            status="Pending"
        )
        my_fees = Fee.objects.filter(student=student).order_by('due_date')

    total_due = sum(fee.amount for fee in my_fees if fee.status in ['Pending', 'Overdue'])
    total_paid = sum(fee.amount for fee in my_fees if fee.status == 'Paid')

    fee_structure = [
        {'course': 'BCA', 'amount': 21500, 'type': 'Semester'},
        {'course': 'B.Com', 'amount': 17000, 'type': 'Semester'},
        {'course': 'BTTM', 'amount': 13000, 'type': 'Semester'},
        {'course': 'B.Sc. Computer Science', 'amount': 20000, 'type': 'Semester'},
        {'course': 'BBA', 'amount': 18500, 'type': 'Semester'},
        {'course': 'BA English', 'amount': 12000, 'type': 'Semester'},
        {'course': 'ETC', 'amount': 22000, 'type': 'Semester'},
    ]

    return render(request, 'fees.html', {
        'student': student,
        'my_fees': my_fees,
        'total_due': total_due,
        'total_paid': total_paid,
        'fee_structure': fee_structure
    })

def pay_fee(request, fee_id):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('login')
    try:
        student = students.objects.get(id=student_id)
    except students.DoesNotExist:
        return redirect('login')

    fee = get_object_or_404(Fee, id=fee_id, student=student)
    if fee.status != 'Paid':
        fee.status = 'Paid'
        fee.save()
        messages.success(request, f"Simulated online payment of ₹{fee.amount} for '{fee.fee_type}' completed successfully!")
    else:
        messages.info(request, f"Fee '{fee.fee_type}' is already marked as Paid.")
    return redirect('fees')

