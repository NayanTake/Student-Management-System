from django.urls import path
from . import views

app_name = 'students'
urlpatterns = [

    # Home and Authentication
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),

    # Dashboards
    path('dashboard/', views.dashboard, name='dashboard'),
    path('my-dashboard/',views.student_dashboard,name='student_dashboard'),

    # Student URLs
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.add_student, name='add_student'),
    path('students/edit/<int:id>/', views.edit_student, name='edit_student'),
    path('students/delete/<int:id>/', views.delete_student, name='delete_student'),

    # Course URLs
    path('courses/', views.course_list, name='course_list'),
    path('courses/add/', views.add_course, name='add_course'),
    path('courses/edit/<int:id>/', views.edit_course, name='edit_course'),
    path('courses/delete/<int:id>/', views.delete_course, name='delete_course'),

    # Enrollment URLs
    path('enrollments/', views.enrollment_list, name='enrollment_list'),
    path('enrollments/add/', views.add_enrollment, name='add_enrollment'),
    path('enrollments/edit/<int:id>/', views.edit_enrollment, name='edit_enrollment'),
    path('enrollments/delete/<int:id>/', views.delete_enrollment, name='delete_enrollment'),

    # Reports
    path('reports/', views.reports, name='reports'),
    path('reports/export/excel/',views.export_reports_excel,name='export_reports_excel'),
    path('reports/export/pdf/',views.export_reports_pdf,name='export_reports_pdf'),
]
