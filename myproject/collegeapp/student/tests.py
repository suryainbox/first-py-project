from django.test import TestCase, Client
from django.urls import reverse
# pyrefly: ignore [missing-import]
from .models import students, Attendance, Mark, Notification, Fee
from teacher.models import Teacher

class StudentProfileTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Create a test student
        self.student = students.objects.create(
            name="John Doe",
            regno="REG123",
            phone=9876543210,
            email="johndoe@example.com",
            password="securepassword",
            course="B.Sc. Computer Science"
        )
        # Create a test teacher
        self.teacher = Teacher.objects.create(
            name="Professor Smith",
            username="smith",
            password="teacherpassword"
        )
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        self.home_url = reverse('home')
        self.profile_url = reverse('profile')
        self.attendance_url = reverse('attendance')
        self.marks_url = reverse('marks')
        self.courses_url = reverse('courses')
        self.notifications_url = reverse('notifications')

        # Teacher URLs
        self.teacher_index_url = reverse('teacher_index')
        self.teacher_register_url = reverse('teacher_register')
        self.teacher_login_url = reverse('teacher_login')
        self.teacher_home_url = reverse('teacher_home')
        self.teacher_attendance_url = reverse('teacher_update_attendance', kwargs={'student_id': self.student.id})
        self.teacher_marks_url = reverse('teacher_update_marks', kwargs={'student_id': self.student.id})
        self.teacher_status_url = reverse('teacher_update_status', kwargs={'student_id': self.student.id})

    def test_registration(self):
        response = self.client.post(self.register_url, {
            'name': 'Jane Doe',
            'regno': 'REG456',
            'password': 'password123',
            'email': 'jane@example.com',
            'phone': '1234567890'
        })
        # Registration redirects to login
        self.assertRedirects(response, self.login_url)
        self.assertTrue(students.objects.filter(regno='REG456').exists())

    def test_login_successful_sets_session(self):
        response = self.client.post(self.login_url, {
            'regno': 'REG123',
            'password': 'securepassword'
        })
        self.assertRedirects(response, self.home_url)
        self.assertEqual(self.client.session.get('student_id'), self.student.id)

    def test_login_failed_does_not_set_session(self):
        response = self.client.post(self.login_url, {
            'regno': 'REG123',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'invalid Register Number or Password')
        self.assertIsNone(self.client.session.get('student_id'))

    def test_profile_default_values(self):
        # First log in the student to set session
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, 200)
        # Check that the student's name, regno, email, phone are defaulted in the HTML value attributes
        self.assertContains(response, 'value="John Doe"')
        self.assertContains(response, 'value="REG123"')
        self.assertContains(response, 'value="9876543210"')
        self.assertContains(response, 'value="johndoe@example.com"')
        self.assertContains(response, 'value="B.Sc. Computer Science"')

    def test_profile_post_saves_details(self):
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        response = self.client.post(self.profile_url, {
            'regno': 'REG123-UPDATED',
            'phone': '1122334455',
            'email': 'john.new@example.com',
            'course': 'B.Com'
        })
        self.assertRedirects(response, self.home_url)
        
        # Verify changes in DB
        self.student.refresh_from_db()
        self.assertEqual(self.student.regno, 'REG123-UPDATED')
        self.assertEqual(self.student.phone, 1122334455)
        self.assertEqual(self.student.email, 'john.new@example.com')
        self.assertEqual(self.student.course, 'B.Com')

    def test_attendance_unauthenticated_redirects(self):
        response = self.client.get(self.attendance_url)
        self.assertRedirects(response, self.login_url)

    def test_attendance_displays_records_and_percentages(self):
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        # Create explicit attendance records
        Attendance.objects.create(student=self.student, subject="Chemistry", total_classes=20, present_classes=15)
        response = self.client.get(self.attendance_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Chemistry')
        # 15/20 classes is 75.0%
        self.assertContains(response, '75.0%')

    def test_marks_unauthenticated_redirects(self):
        response = self.client.get(self.marks_url)
        self.assertRedirects(response, self.login_url)

    def test_marks_displays_subjects_and_grades(self):
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        response = self.client.get(self.marks_url)
        self.assertEqual(response.status_code, 200)
        # Check standard subjects are loaded
        self.assertContains(response, 'Mathematics')
        self.assertContains(response, 'Physics')
        self.assertContains(response, 'Computer Science')
        self.assertContains(response, 'English')
        # Check overall percentages of seeded marks (85.75% for Sem 1, 86.5% for Sem 2, 90.5% for Sem 3)
        self.assertContains(response, '85.75%')
        self.assertContains(response, '86.5%')
        self.assertContains(response, '90.5%')
        # Check that we show empty box/message for empty semesters
        self.assertContains(response, 'No Marks Recorded Yet')

    def test_courses_unauthenticated_redirects(self):
        response = self.client.get(self.courses_url)
        self.assertRedirects(response, self.login_url)

    def test_courses_displays_course_name_and_curriculum_semesters(self):
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        response = self.client.get(self.courses_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'B.Sc. Computer Science')
        # Check that Semester 1 to Semester 6 headers are displayed on the curriculum page
        for i in range(1, 7):
            self.assertContains(response, f'Semester {i}')
        # Check that specific subjects are listed (e.g. Discrete Mathematics, Discrete Physics or introduction names)
        self.assertContains(response, 'Discrete Mathematics')
        self.assertContains(response, 'Machine Learning')

    def test_courses_curriculum_resolves_for_various_courses(self):
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        test_cases = [
            ('BCA', 'Programming Fundamentals (C)', 'Mobile App Development'),
            ('BA English', 'English Literature I', 'Comparative Literature'),
            ('BTTM', 'Principles of Tourism', 'Destination Management'),
            ('ETC', 'Engineering Mathematics I', 'Wireless Communication'),
            ('B.Com', 'Financial Accounting I', 'Management Accounting'),
            ('BBA', 'Principles of Management', 'Entrepreneurship Development'),
        ]

        for course_name, first_sem_sub, last_sem_sub in test_cases:
            self.student.course = course_name
            self.student.save()

            response = self.client.get(self.courses_url)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, course_name)
            self.assertContains(response, first_sem_sub)
            self.assertContains(response, last_sem_sub)


    def test_notifications_unauthenticated_redirects(self):
        response = self.client.get(self.notifications_url)
        self.assertRedirects(response, self.login_url)

    def test_notifications_displays_seeded_categories_and_content(self):
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        response = self.client.get(self.notifications_url)
        self.assertEqual(response.status_code, 200)
        # Check standard seeded categories are listed
        self.assertContains(response, 'Exam Dates')
        self.assertContains(response, 'Result Publications')
        self.assertContains(response, 'College Programme')
        # Check seeded announcement details
        self.assertContains(response, 'Tarang 2026')
        self.assertContains(response, 'TechSolutions Inc.')
        self.assertContains(response, 'Semester 2 Final Examinations Schedule')

    # Teacher portal tests
    def test_teacher_registration(self):
        response = self.client.post(self.teacher_register_url, {
            'name': 'Professor Miller',
            'username': 'miller',
            'password': 'securepassword'
        })
        self.assertRedirects(response, self.teacher_login_url)
        self.assertTrue(Teacher.objects.filter(username='miller').exists())

    def test_teacher_login_successful(self):
        response = self.client.post(self.teacher_login_url, {
            'username': 'smith',
            'password': 'teacherpassword'
        })
        self.assertRedirects(response, self.teacher_home_url)
        self.assertEqual(self.client.session.get('teacher_id'), self.teacher.id)

    def test_teacher_login_failed(self):
        response = self.client.post(self.teacher_login_url, {
            'username': 'smith',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid Username or Password')

    def test_teacher_dashboard_shows_students(self):
        session = self.client.session
        session['teacher_id'] = self.teacher.id
        session.save()

        response = self.client.get(self.teacher_home_url + '?q=John')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'John Doe')
        self.assertContains(response, 'REG123')
        self.assertContains(response, 'Professor Smith')

    def test_teacher_enters_attendance(self):
        session = self.client.session
        session['teacher_id'] = self.teacher.id
        session.save()

        response = self.client.post(self.teacher_attendance_url, {
            'student': self.student.id,
            'subject': 'Mathematics',
            'total': '45',
            'present': '40'
        })
        self.assertRedirects(response, f'/teacher/student/{self.student.id}/?success=attendance')
        
        # Verify DB attendance updated
        att = Attendance.objects.get(student=self.student, subject='Mathematics')
        self.assertEqual(att.total_classes, 45)
        self.assertEqual(att.present_classes, 40)

    def test_teacher_enters_marks(self):
        session = self.client.session
        session['teacher_id'] = self.teacher.id
        session.save()

        response = self.client.post(self.teacher_marks_url, {
            'student': self.student.id,
            'semester': 'Semester 4',
            'subject': 'Physics',
            'internal': '18',
            'external': '75'
        })
        self.assertRedirects(response, f'/teacher/student/{self.student.id}/?success=marks')

        # Verify DB mark updated
        mark = Mark.objects.get(student=self.student, semester='Semester 4', subject='Physics')
        self.assertEqual(mark.internal_marks, 18)
        self.assertEqual(mark.external_marks, 75)

    def test_teacher_enters_status(self):
        session = self.client.session
        session['teacher_id'] = self.teacher.id
        session.save()

        response = self.client.post(self.teacher_status_url, {
            'student': self.student.id,
            'behaviour': 'Excellent',
            'academic': 'Distinction'
        })
        self.assertRedirects(response, f'/teacher/student/{self.student.id}/?success=status')

        # Verify DB student status updated
        self.student.refresh_from_db()
        self.assertEqual(self.student.behaviour_status, 'Excellent')
        self.assertEqual(self.student.academic_status, 'Distinction')

    def test_fees_unauthenticated_redirects(self):
        response = self.client.get(reverse('fees'))
        self.assertRedirects(response, self.login_url)

    def test_fees_displays_records_and_structure(self):
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        # Make student course BCA to test specific seed
        self.student.course = 'BCA'
        self.student.save()

        response = self.client.get(reverse('fees'))
        self.assertEqual(response.status_code, 200)
        # Check that details are rendered
        self.assertContains(response, 'John Doe')
        self.assertContains(response, 'REG123')
        self.assertContains(response, 'BCA')
        
        # Check standard course fee structures
        self.assertContains(response, 'BCA')
        self.assertContains(response, '₹21500')
        self.assertContains(response, 'B.Com')
        self.assertContains(response, '₹17000')
        self.assertContains(response, 'BTTM')
        self.assertContains(response, '₹13000')

        # Check that personal fee statement was auto-seeded
        self.assertTrue(Fee.objects.filter(student=self.student).exists())
        self.assertContains(response, 'Semester 1 Tuition Fee')
        self.assertContains(response, 'Semester 2 Tuition Fee')

    def test_pay_fee_simulation_updates_status(self):
        session = self.client.session
        session['student_id'] = self.student.id
        session.save()

        # Seed a fee directly
        fee = Fee.objects.create(
            student=self.student,
            fee_type="Test Extra Fee",
            amount=500,
            due_date="2026-07-01",
            status="Pending"
        )

        response = self.client.post(reverse('pay_fee', kwargs={'fee_id': fee.id}))
        self.assertRedirects(response, reverse('fees'))
        
        # Verify status is updated to Paid
        fee.refresh_from_db()
        self.assertEqual(fee.status, 'Paid')
