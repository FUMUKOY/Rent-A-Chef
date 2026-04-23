from webbrowser import get
from django.urls import reverse, resolve
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from rac_home .models import menu,Bookings, Dish
from rac_users .models import Chef, Customer,User
from rac_home .models import Bookings
from django.db.models import Q
from rac_customer .models import *
from rac_home .forms import MenuForm, ReportForm, DishForm
from django.shortcuts import get_object_or_404
from rac_home.models import Availability
from django.contrib import messages
from functools import wraps
from django.http import HttpResponseForbidden
from datetime import datetime
from django.utils import timezone

from rac_users.notifications import send_booking_accepted_email, send_booking_rejected_email

user_is_chef = user_passes_test(lambda user: user.is_chef)
def user_chef_required(view_func):
    decorated_view_func = login_required(user_is_chef(view_func))
    return decorated_view_func

def chef_is_accepted(target_status):
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(response, *args, **kwargs):
            try:
                chef = Chef.objects.get(user=response.user)
                current_url_name = resolve(response.path_info).url_name

                if chef.status != target_status:
                    if chef.status == Chef.Status.ACCEPTED and current_url_name != "chef-home":
                        return redirect("chef-home")
                    elif chef.status == Chef.Status.PENDING and current_url_name != "chef-pending":
                        return redirect("chef-pending")
            except Chef.DoesNotExist:
                pass

            return view_func(response, *args, **kwargs)
        return _wrapped_view
    return decorator

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def home(response):
    return render(response, "chef/chef-home.html")

@chef_is_accepted(Chef.Status.PENDING)
@user_chef_required
@login_required
def pending(response):
    return render(response, "authentication/chef/pending.html")

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def acceptedBookings(response):
    return render(response, "chef/chef-booking-a.html")

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def view_menu(response):
    chef = get_object_or_404(Chef, user=response.user)
    menus = menu.objects.filter(chefid_id=chef.user_id)
    dishes = Dish.objects.filter(chef_id=chef.user_id)
    return render(response, "chef/chef-menu.html", {"menus": menus, "dishes": dishes})

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def bookings(response):
    chef = get_object_or_404(Chef, user=response.user)
    bookings = Bookings.objects.filter(chefid_id=chef.user_id, status="Pending")
    return render(response, "chef/chef-booking.html", {"bookings": bookings} )

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def update_menu(response):
    return render(response, "chef/chef-menu-update.html")

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def booking_accepted(request, bookingid):
    booking = get_object_or_404(Bookings, bookingid=bookingid)
    chef = get_object_or_404(Chef, user=request.user)
    status = Availability.objects.filter(chefid=chef.user_id).first()
    
    if booking.status == 'Pending':
        booking.status = 'Accepted'
        booking.save()
        
        # Update chef availability

        if status:
            # Update chef availability status if it exists
            status.status = 'Booked'
            status.save()
        else:
            # Optionally create a new availability record if it doesn't exist
            chef = get_object_or_404(Chef, user=request.user)
            Availability.objects.create(chefid=chef, status='Booked')
        
        # Send email `notifications`
        try:
            send_booking_accepted_email(booking)
            messages.success(request, "Booking accepted. Notification emails have been sent.")
        except Exception as e:
            messages.warning(
                request,
                "Booking accepted but there was an issue sending notification emails."
            )
        
        return redirect('chefs-accepted-bookings')
    
    return render(request, 'chef/chef-booking-a.html', {"bookings": booking})

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def reject_booking(request, bookingid):
    booking = get_object_or_404(Bookings, bookingid=bookingid)
    
    if booking.status == 'Pending':
        booking.status = 'Rejected'
        booking.save()
        
        # Send email notifications
        try:
            send_booking_rejected_email(booking)
            messages.success(request, "Booking rejected. Notification emails have been sent.")
        except Exception as e:
            messages.warning(
                request,
                "Booking rejected but there was an issue sending notification emails."
            )
        
        return redirect('chef-bookings')
    
    return render(request, 'chef/chef-booking.html')
@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def customer_profile(response, id):

    customer_profile = Customer.objects.get(user_id = id)
    #chef_menus = menu.objects.filter(chefid_id=customer_profile.user_id)
    context = {
        "customer_profile": customer_profile,  
    }
    return render(response, "chef/chef-booking.html", context)

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def add_menu(request):
    submitted = False 

    if request.method == "POST":
        form = MenuForm(request.POST, request.FILES)
        if form.is_valid():
            menu = form.save(commit=False)
            chef = get_object_or_404(Chef, user=request.user)
            menu.chefid = chef
            menu.save()
            messages.success(request, "Menu Added!")
            return redirect('chef-menus')

    else:
        form = MenuForm()
        if 'submitted' in request.GET:
            submitted = True

    return render(request, 'chef/add_menu.html', {'form': form, 'submitted': submitted})


@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def edit_menu(response, id):
    menus = menu.objects.get(menuid = id)
    form = MenuForm(instance=menus)

    if response.method == "POST":
        form = MenuForm(response.POST, response.FILES, instance=menus)
        if form.is_valid():
            form.save()
            messages.success(response, "Menu Edited")
            return redirect("chef-menus")
    
    return render(response, "chef/add_menu.html", {"form": form})

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def add_dish(request):
    submitted = False 

    if request.method == "POST":
        form = DishForm(request.POST, request.FILES)
        if form.is_valid():
            dish = form.save(commit=False)
            chef = get_object_or_404(Chef, user=request.user)
            dish.chef = chef
            dish.save()
            messages.success(request, "Dish Added!")
            return redirect('chef-menus')

    else:
        form = DishForm()
        if 'submitted' in request.GET:
            submitted = True

    return render(request, 'chef/add_dish.html', {'form': form, 'submitted': submitted})

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def edit_dish(response, id):
    dish = Dish.objects.get(id = id)
    form = DishForm(instance=dish)

    if response.method == "POST":
        form = DishForm(response.POST, response.FILES, instance=dish)
        if form.is_valid():
            form.save()
            messages.success(response, "Dish Edited!")
            return redirect("chef-menus")
    
    return render(response, "chef/add_dish.html", {"form": form})


@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def booking(response):
    return render(response, "chef/chef-booking.html")

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def messenger(response): 
    return render(response, "chef/chef-messenger.html")

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def report_customer(response, id):
    if response.method == "POST":
        form = ReportForm(response.POST)
        if form.is_valid():
            reports = form.save(commit=False)
            customer = Customer.objects.get(user_id=id)
            reports.author = response.user
            reports.reported = customer.user
            reports.save()
            messages.success(response, "Report submitted successfully")
            return redirect("chefs-accepted-bookings")
    else:
       form = ReportForm()
    return render(response, "chef/report-customer.html", {"form": form})

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def accepted_bookings(response):
   bookings = Bookings.objects.filter(chefid_id = response.user.id, status="Accepted").order_by('date')
   bookings = Bookings.objects.filter(
        chefid_id=response.user.id,
        status__in=['Accepted', 'Confirmed']
    ).order_by('date')
   return render(response, "chef/booking-accepted.html", {"bookings":bookings})

@chef_is_accepted(Chef.Status.ACCEPTED)
@user_chef_required
@login_required
def complete_booking(request, bookingid):
    chef = get_object_or_404(Chef, user=request.user)
    status = Availability.objects.get(chefid=chef.user_id)
    bookings = Bookings.objects.get(bookingid=bookingid)
    booking_date = bookings.date.date() if isinstance(bookings.date, datetime) else bookings.date
 
    if bookings.status == 'Accepted' and timezone.now().date() > booking_date:
        bookings.status = 'Completed'
        bookings.save()
        status.status = 'Available'
        status.save()
        messages.success(request, "Booking successfully completed")
        return redirect(reverse('chefs-accepted-bookings'))
    else:
        messages.error(request, "Booking can only be completed after the booking date has passed.")
        return redirect(reverse('chefs-accepted-bookings'))
    
    return render(request, 'chef/chef-booking.html')