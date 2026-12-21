from datetime import datetime
from io import BytesIO
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.db.models import Q, Count, Sum
from django.db.models.functions import TruncMonth
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from reportlab.platypus import (SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4, landscape
from .models import Student, Course, Enrollment, UserProfile
from .forms import (StudentForm,CourseForm,EnrollmentForm,StudentRegistrationForm)
from .decorators import role_required


# HOME PAGE

def home(request):
    if not request.user.is_authenticated:
        return redirect('students:login')
    if request.user.is_superuser:
        return redirect('students:dashboard')
    profile = UserProfile.objects.filter(user=request.user).first()
    if profile and profile.role == 'Student':
        return redirect('students:student_dashboard')
    if profile and profile.role in ['Admin', 'Staff']:
        return redirect('students:dashboard')
    return redirect('students:login')


# AUTHENTICATION


def user_register(request):
    if request.user.is_authenticated:
        return redirect('students:home')
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Link registered account to an existing student
            student = Student.objects.filter(email__iexact=user.email).first()
            profile, created = UserProfile.objects.get_or_create(user=user,defaults={'role': 'Student'})
            profile.role = 'Student'
            profile.student = student
            profile.save()
            messages.success(request,'Registration successful! Please log in.')
            return redirect('students:login')
    else:
        form = StudentRegistrationForm()
    return render(request,'students/register.html',{'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('students:home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request,username=username,password=password)
        if user is not None:
            login(request, user)
            messages.success(request,f'Welcome, {user.username}!')
            return redirect('students:home')
        messages.error(request,'Invalid username or password.')
    return render(request, 'students/login.html')


@login_required
def user_logout(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request,'You have logged out successfully.')
        return redirect('students:login')
    return redirect('students:home')


# MAIN ADMIN / STAFF DASHBOARD

@role_required('Admin', 'Staff')
def dashboard(request):
    today = timezone.localdate()
    total_students = Student.objects.count()
    total_courses = Course.objects.count()
    total_enrollments = Enrollment.objects.count()
    first_day = today.replace(day=1)
    new_students = Student.objects.filter(
    created_at__date__gte=first_day, created_at__date__lte=today).count()
    recent_students = Student.objects.order_by('id')[:5]
    monthly_data = (
    Student.objects.filter(created_at__year=today.year).annotate(month=TruncMonth('created_at')).values('month').annotate(total=Count('id')).order_by('month'))
    months = ['January', 'February', 'March','April', 'May', 'June','July', 'August', 'September','October', 'November', 'December']
    monthly_counts = [0] * 12
    for item in monthly_data:
        month_number = item['month'].month
        monthly_counts[month_number - 1] = item['total']
    context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'new_students': new_students,
        'recent_students': recent_students,
        'chart_labels': months,
        'chart_data': monthly_counts,
    }
    return render(request,'students/dashboard.html',context)

# STUDENT DASHBOARD


@login_required
def student_dashboard(request):
    if request.user.is_superuser:
        return redirect('students:dashboard')
    profile = UserProfile.objects.filter(user=request.user).select_related('student').first()
    if not profile or profile.role != 'Student':
        return redirect('students:dashboard')
    student = profile.student
    if student:
        enrollments = student.enrollments.select_related('course').all()
    else:
        enrollments = []
    context = {
        'student': student,
        'enrollments': enrollments,
    }
    return render(request,'students/student_dashboard.html',context)


# STUDENT CRUD

@role_required('Admin', 'Staff')
def student_list(request):
    query = request.GET.get('search', '')
    students = Student.objects.all().order_by('id')
    if query:
        students = students.filter( Q(name__icontains=query) | Q(email__icontains=query) | Q(phone__icontains=query))
    paginator = Paginator(students, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'page_obj': page_obj,
        'query': query,
    }
    return render(request,'students/student_list.html',context)


@role_required('Admin', 'Staff')
def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request,'Student added successfully!')
            return redirect('students:student_list')
    else:
        form = StudentForm()
    return render(request,'students/add_student.html',{'form': form})


@role_required('Admin', 'Staff')
def edit_student(request, id):
    student = get_object_or_404(Student, id=id)
    if request.method == 'POST':
        form = StudentForm(request.POST,instance=student)
        if form.is_valid():
            form.save()
            messages.success(request,'Student updated successfully!')
            return redirect('students:student_list')
    else:
        form = StudentForm(instance=student)
    return render(request,'students/edit_student.html',{'form': form,'student': student})


@role_required('Admin', 'Staff')
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    if request.method == 'POST':
        student.delete()
        messages.success(request,'Student deleted successfully!')
        return redirect('students:student_list')
    return render(request,'students/delete_student.html',{'student': student})


# COURSE CRUD

@role_required('Admin', 'Staff')
def course_list(request):
    query = request.GET.get('search', '')
    courses = Course.objects.all().order_by('id')
    if query:
        courses = courses.filter(Q(course_name__icontains=query) | Q(duration__icontains=query))
    paginator = Paginator(courses, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'page_obj': page_obj,
        'courses': page_obj,
        'total_courses': Course.objects.count(),
        'query': query,
    }
    return render(request, 'students/course_list.html', context)


@role_required('Admin', 'Staff')
def add_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Course added successfully!')
            return redirect('students:course_list')
    else:
        form = CourseForm()
    return render(request,'students/add_course.html',{'form': form})


@role_required('Admin', 'Staff')
def edit_course(request, id):
    course = get_object_or_404(Course, id=id)
    if request.method == 'POST':
        form = CourseForm(request.POST,instance=course)
        if form.is_valid():
            form.save()
            messages.success(request,'Course updated successfully!')
            return redirect('students:course_list')
    else:
        form = CourseForm(instance=course)
    return render(request,'students/edit_course.html',{'form': form,'course': course})


@role_required('Admin', 'Staff')
def delete_course(request, id):
    course = get_object_or_404(Course, id=id)
    if request.method == 'POST':
        course.delete()
        messages.success(request,'Course deleted successfully!')
        return redirect('students:course_list')
    return render(request,'students/delete_course.html',{'course': course})


# ENROLLMENT CRUD

@role_required('Admin', 'Staff')
def enrollment_list(request):
    query = request.GET.get('search', '')
    status = request.GET.get('status', '')
    enrollments = Enrollment.objects.select_related('student','course').order_by('id')
    if query:
        enrollments = enrollments.filter(Q(student__name__icontains=query) | Q(student__email__icontains=query) | Q(course__course_name__icontains=query))
    if status:
        enrollments = enrollments.filter(status=status)
    total_enrollments = enrollments.count()
    paginator = Paginator(enrollments, 5)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'page_obj': page_obj,
        'query': query,
        'selected_status': status,
        'total_enrollments': total_enrollments,
        'status_choices': Enrollment.STATUS_CHOICES,
    }
    return render(request,'students/enrollment_list.html',context)


@role_required('Admin', 'Staff')
def add_enrollment(request):
    if request.method == 'POST':
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                messages.success(request,'Enrollment added successfully!')
                return redirect('students:enrollment_list')
            except IntegrityError:
                messages.error(request,'This student is already enrolled in this course.')
    else:
        form = EnrollmentForm()
    return render(request,'students/add_enrollment.html',{'form': form})


@role_required('Admin', 'Staff')
def edit_enrollment(request, id):
    enrollment = get_object_or_404(Enrollment,id=id)

    if request.method == 'POST':
        form = EnrollmentForm(request.POST,instance=enrollment)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                messages.success(request,'Enrollment updated successfully!')
                return redirect('students:enrollment_list')
            except IntegrityError:
                messages.error(request,'Duplicate enrollment is not allowed.')
    else:
        form = EnrollmentForm(instance=enrollment)
    return render(request,'students/edit_enrollment.html',{'form': form,'enrollment': enrollment})


@role_required('Admin', 'Staff')
def delete_enrollment(request, id):
    enrollment = get_object_or_404(Enrollment,id=id)
    if request.method == 'POST':
        enrollment.delete()
        messages.success(request,'Enrollment deleted successfully!')
        return redirect('students:enrollment_list')
    return render(
        request,'students/delete_enrollment.html',{'enrollment': enrollment})


# REPORT FILTER HELPER

def get_filtered_enrollments(request):
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    enrollments = Enrollment.objects.select_related('student','course').all().order_by('-enrollment_date')
    valid_start = None
    valid_end = None
    try:
        if start_date:
            valid_start = datetime.strptime(start_date,'%Y-%m-%d').date()
        if end_date:
            valid_end = datetime.strptime(end_date,'%Y-%m-%d').date()
        if valid_start and valid_end and valid_start > valid_end:
            raise ValueError
    except ValueError:
        start_date = ''
        end_date = ''
        valid_start = None
        valid_end = None

    if valid_start:
        enrollments = enrollments.filter(enrollment_date__gte=valid_start)

    if valid_end:
        enrollments = enrollments.filter(enrollment_date__lte=valid_end)
    
    return enrollments, start_date, end_date


# REPORTS AND ANALYTICS

@role_required('Admin', 'Staff')
def reports(request):
    enrollments, start_date, end_date = (get_filtered_enrollments(request))
    total_students = Student.objects.count()
    total_courses = Course.objects.count()
    total_enrollments = enrollments.count()
    active_enrollments = enrollments.filter(status='Active').count()
    completed_enrollments = enrollments.filter(status='Completed').count()
    cancelled_enrollments = enrollments.filter(status='Cancelled').count()
    # Sum of course fees associated with enrollments.
    # This is not actual collected revenue.
    total_fees = enrollments.aggregate(total=Sum('course__fees'))['total'] or 0
    course_report = Course.objects.annotate(enrollment_count=Count('enrollments',filter=(
                Q(enrollments__enrollment_date__gte=start_date)
                if start_date else Q()) & (
                Q(enrollments__enrollment_date__lte=end_date)
                if end_date else Q()))).order_by('enrollment_count')
    
    context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'active_enrollments': active_enrollments,
        'completed_enrollments': completed_enrollments,
        'cancelled_enrollments': cancelled_enrollments,
        'total_fees': total_fees,
        'course_report': course_report,
        'enrollments': enrollments,
        'start_date': start_date,
        'end_date': end_date,
    }

    return render(request,'students/reports.html',context)


# EXPORT REPORTS TO EXCEL

@role_required('Admin', 'Staff')
def export_reports_excel(request):
    enrollments, start_date, end_date = (get_filtered_enrollments(request))
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Enrollment Report'
    sheet.append(['Enrollment ID','Student Name','Email','Course','Course Fees','Enrollment Date','Status'])

    for enrollment in enrollments:
        sheet.append([
            enrollment.id,
            enrollment.student.name,
            enrollment.student.email,
            enrollment.course.course_name,
            float(enrollment.course.fees),
            enrollment.enrollment_date.strftime('%Y-%m-%d'),
            enrollment.status])
        
    sheet.column_dimensions['A'].width = 18
    sheet.column_dimensions['B'].width = 25
    sheet.column_dimensions['C'].width = 30
    sheet.column_dimensions['D'].width = 25
    sheet.column_dimensions['E'].width = 15
    sheet.column_dimensions['F'].width = 20
    sheet.column_dimensions['G'].width = 15
    response = HttpResponse(content_type=('application/vnd.openxmlformats-officedocument.''spreadsheetml.sheet'))

    response['Content-Disposition'] = ('attachment; filename="enrollment_report.xlsx"')
    workbook.save(response)
    return response


# EXPORT REPORTS TO PDF

@role_required('Admin', 'Staff')
def export_reports_pdf(request):
    enrollments, start_date, end_date = (get_filtered_enrollments(request))
    buffer = BytesIO()
    document = SimpleDocTemplate(buffer,pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = []
    elements.append(
        Paragraph('Student Management System - Enrollment Report',styles['Title']))
    elements.append(Spacer(1, 15))

    if start_date or end_date:
        date_text = (
            f"From: {start_date or 'Beginning'} "
            f"To: {end_date or 'Today'}")
        elements.append(Paragraph(date_text, styles['Normal']))
        elements.append(Spacer(1, 15))
    data = [['ID','Student Name','Email','Course','Fees','Date','Status']]

    for enrollment in enrollments:
        data.append([
            str(enrollment.id),
            enrollment.student.name,
            enrollment.student.email,
            enrollment.course.course_name,
            str(enrollment.course.fees),
            enrollment.enrollment_date.strftime('%Y-%m-%d'),
            enrollment.status
        ])

    table = Table(data,repeatRows=1)
    table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('PADDING', (0, 0), (-1, -1), 7),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.white, colors.whitesmoke]),
        ])) 

    elements.append(table)
    document.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    response = HttpResponse(pdf,content_type='application/pdf')
    response['Content-Disposition'] = ('attachment; filename="enrollment_report.pdf"')
    return response