from django.db import models
from django.conf import settings
# Create your models here.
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
class Bookings(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Accepted', 'Accepted'),
        ('Completed', 'Completed'),
        ('Rejected', 'Rejected'),
    ]
    bookingid = models.AutoField(primary_key=True)
    chefid = models.ForeignKey("rac_users.Chef", on_delete=models.CASCADE,  related_name="chef_id", null=True)
    customerid = models.ForeignKey("rac_users.Customer",  on_delete=models.CASCADE,  related_name="customer_id", null=True)
    guests = models.IntegerField()
    occassion = models.CharField(max_length=50, null=True)
    menu = models.ForeignKey("menu", on_delete=models.CASCADE, null=True, blank=True)
    starter_dish = models.ForeignKey("Dish", on_delete=models.SET_NULL, null=True, blank=True,  related_name="custom_starter")
    main_dish = models.ForeignKey("Dish", on_delete=models.SET_NULL, null=True, blank=True,  related_name="custom_main")
    dessert_dish = models.ForeignKey("Dish", on_delete=models.SET_NULL, null=True, blank=True,  related_name="custom_dessert")
    date = models.DateTimeField(null=False, blank=False)
    special_requirements = models.TextField()
    allergies = models.CharField(max_length=30, null=True)
    price = models.IntegerField(null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    original_price_zar = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    converted_price_usd = models.DecimalField(max_digits=10, decimal_places=2, null=True)
   

    def __str__(self):
        if self.menu:
            return f"{self.customerid.user.first_name} books {self.chefid.user.first_name} with menu {self.menu}"
        else:
            return f"{self.customerid.user.first_name} books {self.chefid.user.first_name} without a menu"
    

class card(models.Model):
    cardid = models.AutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL,  on_delete=models.CASCADE,  related_name="user_card", null=True)
    cardnumber = models.CharField(max_length=30)
    expirydate = models.DateField()
    accountholder = models.CharField(max_length=20)
    cvv = models.CharField(max_length=4)

    def __str__(self):
        return self.name

class Documents(models.Model):
    documentid = models.AutoField(primary_key=True)
    user = models.ForeignKey("rac_users.Chef", on_delete=models.CASCADE, related_name="chef_documents", null=True)
    police_Clearance = models.FileField(upload_to="documents/", null=False)
    id_document = models.FileField(upload_to="documents/", null=False)
    qualification = models.FileField(upload_to="documents/", null=False)
    cv = models.FileField(upload_to="documents", null=False)

    def __str__(self):
        return f"Chef {self.user.user.first_name} {self.user.user.last_name}'s Documents Username: {self.user.user.username}"
    
class Dish(models.Model):
    class Types(models.IntegerChoices):
        STARTER = 1 , "Starter"
        MAIN = 2, "Main"
        DESSERT = 3, "Dessert"

    chef = models.ForeignKey("rac_users.Chef", on_delete=models.CASCADE, related_name="chef_dish", null=False)
    dish_type = models.IntegerField(choices=Types.choices, default=Types.STARTER)
    dish_name = models.CharField(max_length=50, null=False, default="")
    dish_description = models.CharField(max_length=100, default="")
    dish_price = models.IntegerField(default=0)
    dish_img = models.ImageField(upload_to="dishes/", null=False, blank=False)

    def __str__(self):
        return f"{self.chef.user.first_name} {self.chef.user.last_name}'s Dish:  {self.dish_name} "
    

class menu(models.Model):
    menuid = models.AutoField(primary_key=True)
    chefid = models.ForeignKey("rac_users.Chef",  on_delete=models.CASCADE, related_name="chef_menu", null=True)
    menu_name = models.CharField(max_length=25, null=False, default="")
    menu_image = models.ImageField(upload_to="menu/", null=True, blank=True)
    starter = models.CharField(max_length=20)
    starter_description = models.CharField(max_length=100, default="")
    maincourse = models.CharField(max_length=20)
    maincourse_description = models.CharField(max_length=100, default="")
    price = models.IntegerField()
    desert = models.CharField(max_length=20)
    desert_description = models.CharField(max_length=100, default="")
    speciality = models.CharField(max_length=20, choices=CUISINES)

    def __str__(self):
        return f"{self.chefid.user.first_name}'s Menu: {self.menu_name}"

class reports(models.Model):
    reportid = models.AutoField(primary_key=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL,  on_delete=models.CASCADE,  related_name="user_reports", null=True)
    reported = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,  related_name="user_reported", null=True)
    title = models.CharField(max_length=100, null=True)
    reason = models.TextField()

    def __str__(self):
        return f"{self.author.first_name} {self.author.last_name} reported {self.reported.first_name} {self.reported.last_name} "
    

class Reviews(models.Model):
    reviewid = models.AutoField(primary_key=True)
    customerid = models.ForeignKey("rac_users.Customer",  on_delete=models.CASCADE,  related_name="customer_reviews", null=True)
    chefid = models.ForeignKey("rac_users.Chef",  on_delete=models.CASCADE,  related_name="chef_reviewed", null=True)
    rating = models.FloatField()
    description = models.TextField()

    def __str__(self):
        return f'{self.customerid.user.first_name} reviewed {self.chefid.user.first_name}'

class Address(models.Model):
    address_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL,  on_delete=models.CASCADE,  related_name="user_address", null=True)
    street_name = models.CharField(max_length=50)
    house_no  = models.CharField(max_length=4)
    city = models.CharField(max_length=50)
    suburb = models.CharField(max_length=50)
    province = models.CharField(max_length=50)
    postal_code = models.CharField(max_length=4)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}'s Address"

class HelpDesk(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_helpdesk", null=True)
    email = models.EmailField()
    description = models.TextField()

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name} needs help"





class Availability(models.Model):
    STATUS_CHOICES = [
        ('Available', 'Available'),
        ('Booked', 'Booked'),
        ('Unavailable', 'Unavailable'),
    ]
    chefid = models.ForeignKey("rac_users.Chef", on_delete=models.CASCADE, related_name="availability", null=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='Available')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.chefid.user.first_name} - {self.status}"
    
    