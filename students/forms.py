from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Student, Course, Enrollment


# 1. STUDENT FORM

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name','email','phone','age','gender','address']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter student name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control','placeholder': 'Enter email address'}),
            'phone': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter phone number'}),
            'age': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter age'}),
            'gender': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter gender'}),
            'address': forms.Textarea(attrs={'class': 'form-control','placeholder': 'Enter address','rows': 3}),
        }

# 2. COURSE FORM

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['course_name','duration','fees','description']
        widgets = {
            'course_name': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Enter course name'}),
            'duration': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Example: 6 Months'}),
            'fees': forms.NumberInput(attrs={'class': 'form-control','placeholder': 'Enter course fees'}),
            'description': forms.Textarea(attrs={
            'class': 'form-control','placeholder': 'Enter course description','rows': 3}),
        }


# 3. ENROLLMENT FORM


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ['student','course','status']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'course': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


# 4. STUDENT REGISTRATION FORM

class StudentRegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True,widget=forms.EmailInput(attrs={'class': 'form-control','placeholder': 'Enter your email'}))

    class Meta:
        model = User
        fields = ['username','email','password1','password2']
        widgets = {'username': forms.TextInput(attrs={'class': 'form-control','placeholder': 'Choose a username'}),}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-control','placeholder': 'Create password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control','placeholder': 'Confirm password'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('This email address is already registered.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
    