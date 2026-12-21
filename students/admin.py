from django.contrib import admin
from .models import Student, Course, Enrollment, UserProfile


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'email', 'phone', 'age', 'gender')
    search_fields = ('name', 'email', 'phone')
    list_filter = ('gender',)
    ordering = ('id',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('id', 'course_name', 'duration', 'fees')
    search_fields = ('course_name',)
    ordering = ('id',)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'course', 'enrollment_date', 'status')
    search_fields = ('student__name', 'course__course_name')
    list_filter = ('status', 'enrollment_date')
    ordering = ('-enrollment_date',)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'role', 'student')
    search_fields = ('user__username', 'user__email')
    list_filter = ('role',)