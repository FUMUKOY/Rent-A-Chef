from .models import *
from rac_users.models import *
from django import forms
from django.forms import ModelForm
from .models import menu, Bookings
from datetime import date, datetime
from django.contrib.auth.forms import UserChangeForm


MENUS= [("1", "Menu 1"), ("2", "Menu 2"), ("3", "Menu 3")]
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
class BookingForm(ModelForm):
    class Meta:
        model = Bookings
        exclude = ["chefid", "customerid", "status", "price", "starter_dish", "main_dish", "dessert_dish", "original_price_zar", "converted_price_usd"]
        widgets = {
                "guests": forms.NumberInput(attrs={'min': 1, 'max': 10}),
                "occasion": forms.TextInput(attrs={"placeholder": "Specify the occasion of the booking"}),
                "menu": forms.Select(),
                "date": forms.DateTimeInput(attrs={'type': 'datetime-local'}),
                "special_requirements": forms.Textarea(attrs={"placeholder": "Special Requirements/Modifications"}),
                "allergies": forms.TextInput(attrs={"placeholder": "If you have any allergies, mention them. If not type N/A"}),
                
        }
    
    def __init__(self, *args, **kwargs):
        chef = kwargs.pop("chef", None)
        super(BookingForm, self).__init__(*args, **kwargs)
        self.chef = chef

        if chef:
            self.fields["menu"].queryset = menu.objects.filter(chefid = chef)
            print(self.fields['menu'].queryset)
        else:
            self.fields["menu"].queryset = menu.objects.none()

    def clean_date(self):
        booking_date = self.cleaned_data.get("date")

        if not booking_date:
            raise forms.ValidationError("Please select a booking date.")
            
        if isinstance(booking_date, datetime):
            booking_date = booking_date.date()

        if booking_date <= date.today():
            raise forms.ValidationError("Booking must be at least one day in advance.")

        if self.chef and Bookings.objects.filter(
            chefid=self.chef,
            date__date=booking_date
        ).exists():
            raise forms.ValidationError("This chef is already booked on the selected date.")

        return booking_date
    
class CustomBookingForm(ModelForm):
    starter_dish = forms.ModelChoiceField(queryset=Dish.objects.filter(dish_type=Dish.Types.STARTER), required=False)
    main_dish = forms.ModelChoiceField(queryset=Dish.objects.filter(dish_type=Dish.Types.MAIN), required=False)
    dessert_dish = forms.ModelChoiceField(queryset=Dish.objects.filter(dish_type=Dish.Types.DESSERT), required=False)

    class Meta:
        model = Bookings
        exclude = ["menu", "customerid", "chefid", "status", "price", "original_price_zar", "converted_price_usd"]
        widgets = {
                "guests": forms.NumberInput(attrs={'min': 1, 'max': 10}),
                "occasion": forms.TextInput(attrs={"placeholder": "Specify the occasion of the booking"}),
                "menu": forms.Select(),
                "date": forms.DateTimeInput(attrs={'type': 'datetime-local'}),
                "special_requirements": forms.Textarea(attrs={"placeholder": "Special Requirements/Modifications"}),
                "allergies": forms.TextInput(attrs={"placeholder": "If you have any allergies, mention them. If not type N/A"}),
                
        }

    def __init__(self, *args, **kwargs):
        chef = kwargs.pop("chef", None)
        super(CustomBookingForm, self).__init__(*args, **kwargs)
        self.chef = chef

        if chef:
            self.fields['starter_dish'].queryset = Dish.objects.filter(chef=chef, dish_type=Dish.Types.STARTER)
            self.fields['main_dish'].queryset = Dish.objects.filter(chef=chef, dish_type=Dish.Types.MAIN)
            self.fields['dessert_dish'].queryset = Dish.objects.filter(chef=chef, dish_type=Dish.Types.DESSERT)

    def clean_date(self):
        booking_date = self.cleaned_data.get("date")

        if not booking_date:
            raise forms.ValidationError("Please select a booking date.")
            
        if isinstance(booking_date, datetime):
            booking_date = booking_date.date()

        if booking_date <= date.today():
            raise forms.ValidationError("Booking must be at least one day in advance.")

        if self.chef and Bookings.objects.filter(
            chefid=self.chef,
            date__date=booking_date
        ).exists():
            raise forms.ValidationError("This chef is already booked on the selected date.")

        return booking_date

class UserChangeForm(ModelForm):
    class Meta:
        model = Customer
        exclude = ["title", "first_name", "last_name", "gender"]
        widgets = {
            "Email": forms.EmailField(required=True),
            "Location": forms.EmailField(required=True),
        }

class ChefChangeForm(ModelForm):
    class Meta:
        model = Chef
        exclude = ["title", "first_name", "last_name", "gender"]
        widgets = {
            "Email": forms.EmailField(required=True),
            "Location": forms.EmailField(required=True),
            "Specialty": forms.ChoiceField(widget=forms.RadioSelect, choices=CUISINES),
            "Police Clearance": forms.FileField(required=True),
            "ID": forms.FileField(required=True),
            "Qualification": forms.FileField(required=True),
            "CV": forms.FileField(required=True)
        }

class CardForm(ModelForm):
    class Meta:
        model = card  
        exclude = ["cardid", "user"]  
        widgets = {
            "accountholder": forms.TextInput(
                attrs={'class': 'form-control', 'placeholder': 'Account Holder Name'}
            ),
            "cardnumber": forms.TextInput(
                attrs={
                    'class': 'form-control', 
                    'placeholder': 'Card Number', 
                    'maxlength': '16', 
                    'type': 'number', 
                    'pattern': '[0-9]*'
                }
            ),
            "cvv": forms.TextInput(
                attrs={
                    'class': 'form-control', 
                    'placeholder': 'CVV', 
                    'maxlength': '4', 
                    'type': 'number', 
                    'pattern': '[0-9]*'
                }
            ),
            "expirydate": forms.DateInput(
                attrs={
                    'class': 'form-control', 
                    'placeholder': 'Expiry Date (YYYY-MM-DD)', 
                    'type': 'date' 
                }
            )
        }
class HelpDeskForm(ModelForm):
    class Meta:
        model = HelpDesk
        exclude = ["user"]
        widgets = {
            "email": forms.TextInput(attrs={"placeholder": "Enter your email"}),  # Match the field name in your model
            "description_of_problem": forms.Textarea(attrs={"placeholder": "Enter description of issue"}),  # Match the field name in your model
        }


class MenuForm(ModelForm):
   class Meta:
        model = menu
        exclude = ["menuid", "chefid"]
        widgets = {
            "Menu Name": forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Enter the name of your menu"})),
            "Price": forms.IntegerField(    widget=forms.NumberInput(),   min_value=1),
            "Menu Image": forms.ImageField(required=True),
            "Starter Name": forms.CharField(required=True),
            "Starter Description": forms.CharField(required=True, max_length=150),
            "Main Name": forms.CharField(required=True),
            "Main Description": forms.CharField(required=True, max_length=150),
            "Desert Name": forms.CharField(required=True),
            "Desert Description": forms.CharField(required=True, max_length=150),
            "Specialty": forms.ChoiceField(widget=forms.RadioSelect, choices=CUISINES)
        }

class DishForm(ModelForm):
    class Meta:
        model = Dish
        exclude = ["chef"]
        widgets = {
            "dish_type": forms.RadioSelect, 
            "dish_name": forms.TextInput(attrs={"required": True}),
            "dish_description": forms.Textarea(attrs={"required": True, "maxlength": 150}),
            "dish_price": forms.NumberInput(attrs={"min":1}),
            "dish_img": forms.ClearableFileInput(),
        }
        labels = {
            "dish_type": "Dish Type",
            "dish_name": "Dish Name",
            "dish_description": "Dish Description",
            "dish+price": "Dish Price",
            "dish_img": "Dish Image",
        }
    
    def __init__(self, *args, **kwargs):
        super(DishForm, self).__init__(*args, **kwargs)
        if self.instance and self.instance.dish_img:
            self.fields['dish_img'].required = False

class ReportForm(ModelForm):
   class Meta:
    model = reports
    exclude = ["author", "reported"]
    widgets = {
        "Title": forms.CharField(max_length=100, widget=forms.TextInput(attrs={"placeholder": "Enter a title for your report"})),
        "Reason": forms.CharField(widget=forms.Textarea(attrs={"placeholder": "Enter a reason for your report", "rows":4})),
    }

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Reviews
        fields = ['rating', 'description']
        exclude = ["reviewid", "customerid", "chefid"]
        #widgets = {
            #"Rating": forms.IntegerField(widget=forms.NumberInput(attrs={"placeholder": "Rate the chef from 1-5"}),min_value=1,  max_value=5, required=True),
           # "Description": forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Describe your experience"})),
    #}

class AddressForm(ModelForm):
    class Meta:
        model = Address
        exclude = ["address_id", "user"]
        widgets = {
            "Street Name": forms.CharField(max_length=150, required=True),
            "House Number": forms.CharField(max_length=4, required=True),
            "Suburb": forms.CharField(max_length=50, required=True),
            "City": forms.CharField(max_length=50, required=True),
            "Province": forms.CharField(max_length=50, required=True),
            "Postal Code": forms.CharField(max_length=4, required=True)
        }

class UserProfileForm(UserChangeForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'image']  # Fields that can be updated

        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control-file'}),
        }