from django.contrib.auth.forms import UserCreationForm, PasswordResetForm, SetPasswordForm
from django.contrib.auth import get_user_model
from django import forms
from .models import *
from rac_home.models import Documents, Address, Availability
from django.db import transaction
from django.contrib.auth.forms import PasswordChangeForm

TITLES = [("1", "Mr."), ("2", "Ms."), ("3", "Mrs.")]
GENDER = [("1", "Male"), ("2", "Female"), ("3", "Other")]
CUISINES = [
    ("1", "Italian"),
    ("2", "Chinese"),
    ("3", "Indian"),
    ("4", "Mexican"),
    ("5", "Thai"),
    ("6", "Japanese"),
    ("7", "Mediterranean"),
    ("8", "French"),
    ("9", "American"),
    ("10", "Spanish"),
    ("11", "Korean"),
    ("12", "Greek"),
    ("13", "Vietnamese"),
    ("14", "Brazilian"),
    ("15", "Middle Eastern"),
    ("16", "African")
]
class CustomerSignUpForm(UserCreationForm):
    title = forms.ChoiceField(widget=forms.RadioSelect, choices=TITLES)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    email = forms.EmailField(required=True)
    gender = forms.ChoiceField(widget=forms.RadioSelect, choices=GENDER)
    img = forms.ImageField(required=False)
    
    class Meta(UserCreationForm.Meta):
        model = User
        
    
    @transaction.atomic
    def save(self):
        user = super().save(commit=False)
        user.is_customer = True
        user.title = self.cleaned_data.get("title")
        user.first_name = self.cleaned_data.get("first_name")
        user.last_name = self.cleaned_data.get("last_name")
        user.email = self.cleaned_data.get("email")
        user.gender = self.cleaned_data.get("gender")
        user.image = self.cleaned_data.get("img")
        user.save()
        customer = Customer.objects.create(user=user)
        return user


class ChefSignUpForm(UserCreationForm):
    title = forms.ChoiceField(widget=forms.RadioSelect, choices=TITLES)
    first_name = forms.CharField(required=True)
    last_name = forms.CharField(required=True)
    email = forms.EmailField(required=True)
    gender = forms.ChoiceField(widget=forms.RadioSelect, choices=GENDER)
    img = forms.ImageField(required=False)
    id_no = forms.CharField(required=True)
    description = forms.CharField(widget=forms.Textarea, required=True, help_text="Enter a description of your culinary experience.")
    speciality = forms.ChoiceField(widget=forms.RadioSelect, choices=CUISINES)
    police_clearance = forms.FileField(required=True)
    id_document = forms.FileField(required=True)
    qualification = forms.FileField(required=True)
    cv = forms.FileField(required=True)
    class Meta(UserCreationForm.Meta):
        model = User
        
    
    @transaction.atomic
    def save(self):
        user = super().save(commit=False)
        user.is_chef = True
        user.title = self.cleaned_data.get("title")
        user.first_name = self.cleaned_data.get("first_name")
        user.last_name = self.cleaned_data.get("last_name")
        user.email = self.cleaned_data.get("email")
        user.gender = self.cleaned_data.get("gender")
        user.image = self.cleaned_data.get("img")
        user.save()
        chef = Chef.objects.create(user=user)
        chef.id_no = self.cleaned_data.get("id_no")
        chef.description = self.cleaned_data.get("description")
        chef.speciality = self.cleaned_data.get("speciality")
        chef.save()
        
        Documents.objects.create(
            user = chef,
            police_Clearance = self.cleaned_data.get("police_clearance"),
            id_document = self.cleaned_data.get("id_document"),
            qualification = self.cleaned_data.get("qualification"),
            cv = self.cleaned_data.get("cv")
        )
        Availability.objects.create(
            chefid=chef, 
            status='Available'
        )
        return user

class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['old_password'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Current Password'})
        self.fields['new_password1'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'New Password'})
        self.fields['new_password2'].widget = forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm New Password'})


class SetPasswordForm(SetPasswordForm):
    class Meta:
        model = get_user_model()
        fields = ['new_password1', 'new_password2']


class PasswordResetForm(PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super(PasswordResetForm, self).__init__(*args, **kwargs)