
from django.db import models
from django.contrib.auth.models import User


# STUDENT Table

class Student(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

# COURSE Table

class Course(models.Model):
    course_name = models.CharField(max_length=100,unique=True)
    duration = models.CharField(max_length=50)
    fees = models.DecimalField(max_digits=10,decimal_places=2)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.course_name


# ENROLLMENT TABLE

class Enrollment(models.Model):
    STATUS_CHOICES = [('Active', 'Active'),('Completed', 'Completed'),('Cancelled', 'Cancelled'),]
    student = models.ForeignKey(Student,on_delete=models.CASCADE,related_name='enrollments')
    course = models.ForeignKey(Course,on_delete=models.CASCADE,related_name='enrollments')
    enrollment_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='Active')

    class Meta:
        constraints = [models.UniqueConstraint(fields=['student', 'course'],name='unique_student_course')]

    def __str__(self):
        return f"{self.student.name} - {self.course.course_name}"

# USER PROFILE Table

class UserProfile(models.Model):
    ROLE_CHOICES = [('Admin', 'Admin'),('Staff', 'Staff'),('Student', 'Student'),]
    user = models.OneToOneField(User,on_delete=models.CASCADE,related_name='profile')
    role = models.CharField(max_length=20,choices=ROLE_CHOICES,default='Student')
    student = models.OneToOneField(Student,on_delete=models.SET_NULL,null=True,blank=True,related_name='user_profile')

    def __str__(self):
        return f"{self.user.username} - {self.role}"
