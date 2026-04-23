from django.contrib import admin
from .models import User, Customer, Chef

# Register Customer and Chef as separate models
admin.site.register(User)
admin.site.register(Customer)
admin.site.register(Chef)
