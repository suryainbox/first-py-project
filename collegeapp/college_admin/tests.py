from django.test import TestCase, Client
from django.urls import reverse
from student.models import students, Fee

class AdminFeesViewsTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Create a test student
        self.student = students.objects.create(
            name="John Doe",
            regno="REG999",
            phone=9876543210,
            email="johndoe@example.com",
            password="securepassword",
            course="BCA"
        )
        
        # Log in as admin in session
        session = self.client.session
        session['admin_logged_in'] = True
        session.save()

    def test_admin_fees_page_displays_rupees_and_structure(self):
        # Create a fee record for the student
        fee = Fee.objects.create(
            student=self.student,
            fee_type="Tuition Fee",
            amount=12345.00,
            due_date="2026-06-30",
            status="Pending"
        )

        response = self.client.get(reverse('admin_fees'))
        self.assertEqual(response.status_code, 200)

        # Verify that amount displays with the Rupees symbol
        self.assertContains(response, '₹12345')

        # Verify that course fee structure header and some course details are displayed
        self.assertContains(response, 'Course Fee Structure')
        self.assertContains(response, 'BCA')
        self.assertContains(response, '₹21500')
        self.assertContains(response, 'B.Com')
        self.assertContains(response, '₹17000')

        # Verify student search input and button exist on the page
        self.assertContains(response, 'id="student_search"')
        self.assertContains(response, 'Search student by name or Reg No...')
        self.assertContains(response, 'onclick="filterStudents()"')

    def test_admin_fees_page_all_statuses(self):
        # Create different fee statuses
        Fee.objects.create(student=self.student, fee_type="Tuition 1", amount=1000, due_date="2026-06-30", status="Pending")
        Fee.objects.create(student=self.student, fee_type="Tuition 2", amount=2000, due_date="2026-06-30", status="Paid")
        Fee.objects.create(student=self.student, fee_type="Tuition 3", amount=3000, due_date="2026-06-30", status="Overdue")

        # Query with status="All"
        response = self.client.get(reverse('admin_fees') + '?status=All')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Tuition 1')
        self.assertContains(response, 'Tuition 2')
        self.assertContains(response, 'Tuition 3')

        # Query with status=""
        response2 = self.client.get(reverse('admin_fees') + '?status=')
        self.assertEqual(response2.status_code, 200)
        self.assertContains(response2, 'Tuition 1')
        self.assertContains(response2, 'Tuition 2')
        self.assertContains(response2, 'Tuition 3')

    def test_admin_student_report_displays_rupees(self):
        # Create a fee record
        fee = Fee.objects.create(
            student=self.student,
            fee_type="Exam Fee",
            amount=2500.00,
            due_date="2026-06-30",
            status="Pending"
        )

        response = self.client.get(reverse('admin_student_report', kwargs={'student_id': self.student.id}))
        self.assertEqual(response.status_code, 200)

        # Verify that amount displays with the Rupees symbol in student report
        self.assertContains(response, '₹2500')

