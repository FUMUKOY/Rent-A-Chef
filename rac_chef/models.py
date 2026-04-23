from django.db import models



# Create your models here.
class Chef(models.Model):
    class Status(models.IntegerChoices):
        PENDING = 1 , "Pending"
        ACCEPTED = 2, "Accepted"
        REJECTED = 3, "Rejected"
    
    status = models.IntegerField(choices=Status.choices, default=Status.PENDING)

