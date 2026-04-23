
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.templatetags.static import static


class User(AbstractUser):
    is_customer = models.BooleanField(default=False)
    is_chef = models.BooleanField(default=False)
    title = models.CharField(max_length=20)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    gender = models.CharField(max_length=20)
    image = models.ImageField(upload_to="profile/", null=True, blank=True)
    
    @property
    def avatar(self):
        try:
            avatar = self.image.url
        except:
            avatar = static("images/avatar.svg")
        
        return avatar
    
    def __str__(self):
        if self.is_chef:
            return f"Chef: {self.first_name} {self.last_name} Status: {self.chef.get_status_display()}"
        else:
            return f"Customer: {self.first_name} {self.last_name} "

class Chef(models.Model):
    class Status(models.IntegerChoices):
        PENDING = 1 , "Pending"
        ACCEPTED = 2, "Accepted"
        REJECTED = 3, "Rejected"
    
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

    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    id_no = models.CharField(max_length=20)
    description = models.TextField(null=False)
    speciality = models.CharField(max_length=100, null=False, choices=CUISINES)
    status = models.IntegerField(choices=Status.choices, default=Status.PENDING)


    def __str__(self):
        return f"Chef: {self.user.first_name} {self.user.last_name} Status: {self.get_status_display()}"
  

class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"
   


