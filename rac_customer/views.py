from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_GET
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.db.models import Q
from rac_users.models import *
from rac_home.models import *
from rac_users.forms import CUISINES
from rac_home.forms import *
from django.contrib import messages
from rac_home.models import Availability
from datetime import date
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render
from rac_users.models import Chef, Customer  # Assuming these are your models
from rac_home.models import Bookings, menu, Dish
from paypal.standard.forms import PayPalPaymentsForm
from django.conf import settings

user_is_customer = user_passes_test(lambda user: user.is_customer)
def user_customer_required(view_func):
    decorated_view_func = login_required(user_is_customer(view_func))
    return decorated_view_func


@user_customer_required
@login_required
def home(response):
    if response.method == "POST":
        pass
    return render(response, "customer/home.html")


@user_customer_required
@login_required
def search(response):
    if response.method == 'POST':
        searched = response.POST.get('searched', '').strip().capitalize()  # Capitalize to match cuisine display names
        
        # Find cuisine code that matches the searched term
        cuisine_code = next((code for code, name in Chef.CUISINES if name == searched), None)
        
        # Filter chefs by first name or matching cuisine code
        chefs = Chef.objects.filter(
            Q(user__first_name__icontains=searched) | Q(speciality=cuisine_code)
        )
        
        # Filter availability for chefs matching the search criteria
        status = Availability.objects.filter(
            chefid__in=chefs, 
            status='Available'
        )
        
        return render(response, 'customer/search_chef.html', {
            'searched': searched,
            'chefs': chefs,
            'status': status
        })
    
    return render(response, 'customer/search_chef.html')

@user_customer_required
@login_required
def chef(response, cuisine):
        if cuisine == "all":
            chefs = Chef.objects.all()
        else:
            chefs = Chef.objects.filter(speciality=cuisine)
        context = {
                "chefs": chefs,
            }    
        return render(response, "customer/chef.html", context)
    
    

@user_customer_required
@login_required
def chef_profile(response, id):
    chef_profile = Chef.objects.get(user_id = id)
    chef_menus = menu.objects.filter(chefid_id=chef_profile.user_id)
    chef_dishes = Dish.objects.filter(chef_id = chef_profile.user_id)
    context = {
        "chef_profile": chef_profile,
        "chef_menus": chef_menus,
        "chef_dishes": chef_dishes,
    }
    return render(response, "customer/chef_profile.html", context)

@require_GET
def get_bookings(response):
    chef_id = response.GET.get("chef_id")
    bookings = Bookings.objects.filter(chefid_id = chef_id).values('date')
    events = [
        {
            "title": "Booked", 
            "start": booking["date"].date().strftime('%Y-%m-%d'),
            "allDay": True
        }
        for booking in bookings
    ]
    return JsonResponse(events, safe=False)

@user_customer_required
@login_required
def book_chef(request, id):
    chef_profile = get_object_or_404(Chef, user_id=id)
    customer = get_object_or_404(Customer, user=request.user)
    
    if request.method == "POST":
        form = BookingForm(request.POST, chef=chef_profile)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.customerid = customer
            booking.chefid = chef_profile
            booking.price = form.cleaned_data['menu'].price * form.cleaned_data['guests']
            booking.status = 'Pending' 
            booking.save()
            
            messages.success(request, "Booking submitted successfully! Awaiting chef confirmation.")
            return redirect('bookings')
    else:
        form = BookingForm(chef=chef_profile)
    
    context = {"form": form, "chef_profile": chef_profile}
    return render(request, "customer/book.html", context)

def bookings(request):
    bookings = Bookings.objects.filter(
    customerid_id=request.user.id,
    status__in=['Accepted', 'Confirmed']
    ).order_by('date')
    return render(request, "customer/bookings.html", {"bookings": bookings})

from decimal import Decimal
from .utils import CurrencyConverter

@login_required
def proceed_to_payment(request, booking_id):
    booking = get_object_or_404(Bookings, bookingid=booking_id)
    
    # Verifying if the booking is accepted and belongs to user
    if booking.customerid.user != request.user or booking.status != 'Accepted':
        messages.error(request, "Invalid booking or payment not available yet.")
        return redirect('bookings')
    
    # Converting the price to USD
    converter = CurrencyConverter()
    price_in_usd = converter.convert_to_usd(booking.price)
    
    # Store original and converted prices for reference
    booking.original_price_zar = booking.price
    booking.converted_price_usd = price_in_usd
    booking.save()
    
    # PayPal payment setup
    paypal_dict = {
        "business": settings.PAYPAL_RECEIVER_EMAIL,
        "amount": str(price_in_usd),
        "item_name": f"Chef Booking with {booking.chefid.user.first_name}",
        "invoice": str(booking.bookingid),
        "currency_code": "USD",  # Explicitly set currency to USD
        "notify_url": request.build_absolute_uri(reverse('paypal-ipn')),
        "return": request.build_absolute_uri(reverse('payment_success', args=[booking.bookingid])),
        "cancel_return": request.build_absolute_uri(reverse('payment_cancel', args=[booking.bookingid])),
        "custom": str(booking.bookingid),
    }
    
    form = PayPalPaymentsForm(initial=paypal_dict)
    context = {
        "form": form,
        "booking": booking,
        "price_zar": booking.price,
        "price_usd": price_in_usd,
        "exchange_rate": converter.get_exchange_rate(),
        "chef_profile": booking.chefid
    }
    return render(request, "customer/payment.html", context)

@user_customer_required
@login_required
def custom_book_chef(response, id):
    chef_profile = Chef.objects.get(user_id = id)
    if response.method == "POST":
        form = CustomBookingForm(response.POST, chef = chef_profile)
        if form.is_valid():
            booking = form.save(commit=False)
            customer = get_object_or_404(Customer, user=response.user)
            booking.chefid = chef_profile
            booking.customerid = customer
            starter_chosen = form.cleaned_data.get("starter_dish")
            main_chosen = form.cleaned_data.get("main_dish")
            dessert_chosen = form.cleaned_data.get("dessert_dish")
            no_of_guests = form.cleaned_data["guests"]
            total_price = 0
            if starter_chosen:
                total_price += starter_chosen.dish_price
                booking.starter_dish = starter_chosen 
            if main_chosen:
                total_price += main_chosen.dish_price
                booking.main_dish = main_chosen
            if dessert_chosen:
                total_price += dessert_chosen.dish_price
                booking.dessert_dish = dessert_chosen
            
            booking.price = total_price * no_of_guests
            booking.save()
            messages.success(response, "Booking successful")
            return redirect('customer-home')
    else:
        form = CustomBookingForm(chef = chef_profile)
    
    context = {
        "form": form,
        "chef_profile": chef_profile
    }
    return render(response, "customer/custom-book.html", context)

from django.views.decorators.csrf import csrf_exempt
from rac_users.notifications import (
    send_payment_success_email,
    send_payment_cancelled_email,
    send_booking_rejected_email,
    send_booking_accepted_email
)

@csrf_exempt
def payment_success(request, booking_id):
    booking = get_object_or_404(Bookings, bookingid=booking_id)
    
    
    
    # Sending sucess email notification
    try:
        send_payment_success_email(booking)
        messages.success(
            request, 
            "Payment successful! Booking confirmed. Confirmation emails have been sent."
        )
    except Exception as e:
        messages.warning(
            request,
            "Payment processed but there was an issue sending confirmation emails. Please contact support."
        )
    
    return redirect('bookings')

@csrf_exempt
def payment_cancel(request, booking_id):
    booking = get_object_or_404(Bookings, bookingid=booking_id)
    
    # Updatin the booking status
   
    # Sending cancel email notification
    try:
        send_payment_cancelled_email(booking)
        messages.warning(
            request, 
            "Payment was cancelled. Your booking has been cancelled. Notification emails have been sent."
        )
    except Exception as e:
        messages.warning(
            request,
            "Booking cancelled but there was an issue sending notification emails."
        )
    
    return redirect('bookings')


@user_customer_required
@login_required
def report_chef(response, id):
    if response.method == "POST":
        form = ReportForm(response.POST)
        if form.is_valid():
            reports = form.save(commit=False)
            chef = Chef.objects.get(user_id=id)
            reports.author = response.user
            reports.reported = chef.user
            reports.save()
            messages.success(response, "Report submitted successfully")
            return redirect(reverse("chef-profile", kwargs={"id": id}))
    else:
       form = ReportForm()
    return render(response, "customer/report-chef.html", {"form":form})

@user_customer_required
@login_required
def review_chef(response,id):
    chef_profile = Chef.objects.get(user_id = id)
    reviews = Reviews.objects.filter(chefid_id=chef_profile.user_id)
   
    return render(response, "customer/review.html", {"reviews":reviews})

@user_customer_required
@login_required
def submit_review(request, chefid):
    if request.method == "POST":
        try:
            reviews = Reviews.objects.get(customerid=request.user.id, chefid=chefid)
            form = ReviewForm(request.POST, instance=reviews)
            form.save()            
            return redirect(reverse("chef-profile", kwargs={"id": chefid}))
        except Reviews.DoesNotExist:
            form = ReviewForm(request.POST)
            if form.is_valid():
                data = Reviews()
                data.rating = form.cleaned_data['rating']
                data.description = form.cleaned_data['description']                
                data.save()
                review = form.save(commit=False)
                review.customerid = Customer.objects.get(user=request.user)
                review.chefid = Chef.objects.get(user=chefid)
                review.save()
                messages.success(request, "Review submitted successfully")
                return redirect(reverse("chef-profile", kwargs={"id": chefid}))
    return render(request, "customer/submit_reviews.html")
